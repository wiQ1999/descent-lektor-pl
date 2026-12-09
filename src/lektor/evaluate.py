"""Ocena automatyczna podejść E3 i wybór najlepszego (D38). Uruchamiać w .venv (Whisper, VoiceEncoder Chatterboxa).

Dla każdego podejścia z takes.jsonl:
  - ASR (Whisper large-v3-turbo): CER, ucięta końcówka (ostatnie słowo tekstu poza końcem transkrypcji)
    i zgubiony fragment (najdłuższy ciąg słów tekstu bez odpowiednika w transkrypcji);
  - podobieństwo barwy do referencji głosu (VoiceEncoder);
  - tempo: znaki na sekundę mowy (bez ciszy na brzegach) wobec tempa oczekiwanego z D34.
Wyniki trafiają do evals.jsonl (wznawianie). select() wybiera podejście dla każdego fragmentu (choice.json)
i zapisuje odrzucone do ponownego podejścia (retake.json: fragment -> [podejście, tempo]).
Głosy ElevenLabs (D80) wybierają tylko spośród podejść ElevenLabs; podejścia OmniVoice tych głosów biorą
udział w wyborze tylko wtedy, gdy fragment nie ma jeszcze żadnego podejścia ElevenLabs.
"""
import json
import os
import re
import statistics
import sys
import unicodedata

from . import db, eleven, paths
from . import direction as D
from .normalize import cardinal
from .synth import inherited, load_state, take_path, takes_for

ASR_MODEL = 'openai/whisper-large-v3-turbo'
ASR_WINDOW_S = 30       # dłuższe nagranie Whisper czyta w trybie ze znacznikami czasu
ASR_NAMES = re.compile(r'\b(kelly|kelli|kehli)\b')      # tak Whisper zapisuje „Keli” (D70)
TILE_LETTERS = {'a': 'a', 'b': 'be'}                    # kafle planszy: tekst „sześć be”, Whisper „6B”
REF_CPS = 10.3          # naturalne tempo referencji dubbingu (znaki na sekundę), speed 1,2 daje ok. 12,1
ELEVEN_CPS = 14.7       # eleven_v4 przy speed 1,0: mediana 11 nagrań z rundy 2 E11 (D80)
MAX_CER = 0.08          # fragmenty od SHORT znaków; krótsze (nazwy, wartości) ASR myli częściej
MAX_CER_SHORT = 0.25
SHORT = 30
MAX_LOST = 6            # tyle znaków z rzędu bez odpowiednika w transkrypcji (bez spacji) to zgubiony fragment
SIM_DROP = 0.08         # barwa: odrzucenie poniżej mediany głosu minus SIM_DROP
SIM_MIN_S = 2.5         # krótsze nagrania mają w VoiceEncoderze systematycznie niższe podobieństwo
MIN_SPEECH_S = 0.15     # mniej mowy to pusty wynik (model czasem milczy przy tekstach z 1–3 znaków)
CPS_RANGE = (0.6, 1.6)  # tempo poza tym zakresem względem oczekiwanego (fragmenty od 15 znaków)
RETAKE_SLOWER = 0.1     # ucięta końcówka: ponowne podejście wolniej (D34)
END_RMS, END_GAP = 0.08, 0.11   # mowa urwana przy końcu pliku (speech_end)
MAX_PAUSE = 1.2         # pauza w środku kwestii (s); na podejściach M2 najdłuższa zdrowa ma ok. 1 s
RETAKES = 3             # tyle ponownych podejść, zanim fragment trafi na listę odsłuchu (D38, E7)
# E22 (D120): kwestia zakończona wielokropkiem ma przeciągnięte ostatnie słowo. Urwane „że…” Syrusa trwało 0,10 s,
# poprawne „z…” Chance 0,64 s (znaczniki czasu słów Whispera).
ELLIPSIS_MIN_S = 0.25
# Wzór wielokropka to podejścia ElevenLabs (34 wybrane, odsłuch: wzorowe). Ostatnie słowo:
# - jest przeciągnięte: czas na literę wobec mediany pozostałych słów kwestii najmniej 0,92 (mediana 1,58); próg 0,95
#   po odsłuchu (narrator z 0,90 brzmiał na pośpieszny), więc jedno podejście ElevenLabs (0,92) ma uwagę tylko w raporcie;
# - cichnie: druga połowa słowa głośniejsza od pierwszej o ponad 3 dB w 1 z 34 (OmniVoice: 35 z 456);
# - kończy frazę: Whisper stawia po nim kropkę albo wielokropek, nie przecinek, pytajnik ani nic (OmniVoice: 22% podejść).
ELLIPSIS_MIN_STRETCH = 0.95
ELLIPSIS_MAX_RISE_DB = 3.0
# Wielokropek w środku kwestii: Whisper zamyka słowo przed nim dopiero na początku następnego, więc pauza wchodzi w czas
# słowa i wystarcza samo rozciągnięcie. ElevenLabs (51 wielokropków w 60 kwestiach): 5. centyl 0,95, mediana 1,5;
# poniżej 0,9 tylko 2. OmniVoice (127 w 140 kwestiach): mediana 1,24, poniżej 0,9 13.
ELLIPSIS_MID_MIN_STRETCH = 0.9
# E22: kwestia kończąca się samogłoską. Końcowy odcinek o małej liczbie przejść przez zero (samogłoska, nie „s” ani „t”)
# głośniejszy niż mediana mowy -30 dB ma trwać co najmniej 90 ms i sięgać mediany -13 dB. Whisper dopisuje zgubioną
# samogłoskę z kontekstu („Frest” -> „Frestu”), więc kontrola tekstu tego nie widzi. Żołnierz Harriet (odsłuch: „u”
# zgubione albo mocno wyciszone w 6 próbkach): wykryte 5; losowe zakończenia na samogłoskę: OmniVoice 2 z 60, ElevenLabs 2 z 25.
# Na całej grze reguła oznacza 918 z 8363 wybranych podejść, a odsłuch 24 z nich potwierdził 4 (D120), więc nie jest
# uwagą: przy kilku podejściach `select` woli to z wyraźną samogłoską na końcu, ale nie zleca ponownego podejścia.
END_VOWEL_MIN_MS, END_VOWEL_MIN_DB, END_VOWEL_ZCR = 90, -13.0, 0.25
VOWELS = 'aąeęioóuy'


def ends_with_ellipsis(text):
    return text.rstrip().endswith(('…', '...'))


def ends_with_vowel(text):
    """Ostatnia litera kwestii (bez interpunkcji) to samogłoska; kwestii z wielokropkiem na końcu nie liczymy."""
    if ends_with_ellipsis(text):
        return False
    letters = re.sub(r'[^\w]+$', '', text.strip())
    return bool(letters) and letters[-1].lower() in VOWELS


def final_vowel(y, sr=16000):
    """(ms, dB) końcowej samogłoski: ostatni odcinek mowy o małej liczbie przejść przez zero, bez cichego wybrzmienia;
    dB to szczyt odcinka wobec mediany mowy. (0, None), gdy mowa kończy się głoską szumiącą albo zwartą."""
    import librosa
    import numpy as np
    rms = librosa.feature.rms(y=y, frame_length=400, hop_length=160)[0]
    db = 20 * np.log10(rms + 1e-6)
    zcr = librosa.feature.zero_crossing_rate(y, frame_length=400, hop_length=160)[0]
    speech = np.where(db > db.max() - 40)[0]
    if not len(speech):
        return 0, None
    med, end = float(np.median(db[speech])), speech[-1]
    k = end
    while k >= 0 and zcr[k] < END_VOWEL_ZCR:
        k -= 1
    run = db[k + 1:end + 1]
    if not len(run):
        return 0, None
    return int((run > med - 30).sum()) * 10, round(float(run.max() - med), 1)


def has_mid_ellipsis(text):
    return bool(re.search(r'(…|\.\.\.)(?!\s*$)', text.rstrip()))


def last_word_s(chunks, text):
    """Czas ostatniego słowa tekstu w transkrypcji ze znacznikami słów (s). 0.0, gdy Whisper go nie słyszy (ostatnie
    usłyszane to przedostatnie słowo tekstu) albo słyszy po nim dodatkowe słowo. Słowo zapisane inaczej (imię:
    „Drys” jako „Drajs”) liczy się jako ostatnie."""
    ref = words(text)
    if not ref or not chunks:
        return 0.0
    last = chunks[-1]
    hyp = words(last['text'])
    start, end = last.get('timestamp') or (None, None)
    if not hyp or start is None or end is None:
        return 0.0
    if not (similar(ref[-1], hyp[-1]) or hyp[-1].endswith(ref[-1])):
        before = words(chunks[-2]['text']) if len(chunks) > 1 else []
        if len(ref) > 1 and similar(ref[-2], hyp[-1]) or before and similar(ref[-1], before[-1]):
            return 0.0
    return round(end - start, 2)


def last_word_stretch(chunks, text):
    """Stosunek czasu na literę ostatniego słowa do mediany słów od trzech liter przed nim; None, gdy brak danych."""
    if not last_word_s(chunks, text):
        return None
    rates = []
    for c in chunks[:-1]:
        n = sum(len(w) for w in words(c['text']))
        start, end = c.get('timestamp') or (None, None)
        if n >= 3 and start is not None and end is not None and end > start:
            rates.append((end - start) / n)
    if len(rates) < 2:
        return None
    n = len(words(text)[-1])        # litery słowa z tekstu: Whisper dopisuje końcówkę słowa urwanego w tekście
    return round(last_word_s(chunks, text) / n / statistics.median(rates), 2)


def end_tone(chunks, text):
    """Interpunkcja Whispera po ostatnim słowie, gdy nie brzmi jak zawieszenie głosu: ',' albo '' (fraza urwana
    w pół), '?' albo '!' (tekst ich przed wielokropkiem nie ma). None: kropka, wielokropek albo brak danych."""
    if not chunks or not last_word_s(chunks, text):
        return None
    t = chunks[-1]['text'].strip()
    if t.endswith(('...', '…', '.')):
        return None
    p = t[-1] if t and not t[-1].isalnum() else ''
    before = re.sub(r'(…|\.\.\.)\s*$', '', text.rstrip())[-1:]
    return None if p and p in '?!' and before and before in '?!' else p


def last_word_rise(y, chunks, text, sr=16000):
    """O ile dB druga połowa ostatniego słowa jest głośniejsza od pierwszej (zawieszony głos cichnie); None bez danych."""
    import numpy as np
    if not last_word_s(chunks, text):
        return None
    a, b = (int(x * sr) for x in chunks[-1]['timestamp'])
    w = np.asarray(y[a:min(b, len(y))], dtype=np.float64)
    if len(w) < 0.04 * sr:
        return None
    h = len(w) // 2
    db = [20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9) for x in (w[:h], w[h:])]
    return round(float(db[1] - db[0]), 1)


def mid_ellipses(chunks, text):
    """Wielokropki w środku kwestii: rozciągnięcie słowa przed każdym (jak w last_word_stretch; czas słowa obejmuje
    pauzę po nim, bo Whisper zamyka je na początku następnego). Słowa tekstu i Whispera wyrównane po pisowni; słowo
    bez odpowiednika pomija się."""
    import difflib
    ref, marks = [], []
    for tok in re.findall(r'\S+', text.rstrip()):
        ws = words(tok)
        if ws:
            ref += ws
            marks += [False] * (len(ws) - 1) + [bool(re.search(r'…|\.\.\.', tok))]
    if marks:
        marks[-1] = False                       # wielokropek na końcu mierzy last_word_s
    hyp, spans = [], []
    for c in chunks:
        start, end = c.get('timestamp') or (None, None)
        for w in words(c['text']):
            hyp.append(w); spans.append((start, end))
    rates = [(e - s) / len(w) for w, (s, e) in zip(hyp, spans) if len(w) >= 3 and s is not None and e is not None and e > s]
    if len(rates) < 3:
        return []
    med, out = statistics.median(rates), []
    for blk in difflib.SequenceMatcher(None, ref, hyp, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            i, j = blk.a + k, blk.b + k
            s, e = spans[j]
            if marks[i] and s is not None and e is not None and e > s:
                out.append(round((e - s) / len(ref[i]) / med, 2))
    return out


def ellipsis_faults(e):
    """Powody uwagi 'wielokropek' z pomiarów ostatniego słowa (pusta lista: zawieszenie jak w ElevenLabs)."""
    out = []
    if e.get('last_word_s') is not None and e['last_word_s'] < ELLIPSIS_MIN_S:
        out.append('urwane')
    if e.get('last_word_stretch') is not None and e['last_word_stretch'] < ELLIPSIS_MIN_STRETCH:
        out.append('pospiech')
    if e.get('last_word_tone') is not None:
        out.append('intonacja')
    if e.get('last_word_rise') is not None and e['last_word_rise'] > ELLIPSIS_MAX_RISE_DB:
        out.append('glosniej')
    if e.get('mid_stretch') is not None and e['mid_stretch'] < ELLIPSIS_MID_MIN_STRETCH:
        out.append('srodek')
    return out


def words(s):
    s = unicodedata.normalize('NFC', s.lower())
    s = ASR_NAMES.sub('keli', s)
    s = re.sub(r'(\d)([ab])\b', lambda m: '%s %s' % (m.group(1), TILE_LETTERS[m.group(2)]), s)
    s = re.sub(r'\d+', lambda m: cardinal(int(m.group())), s)
    return re.sub(r'[^\w ]', ' ', s).split()


def distance(a, b):
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, cb in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (ca != cb))
    return d[-1]


def similar(a, b):
    return distance(a, b) <= max(1, len(a) // 3)


def missing_run(ref, hyp):
    """Najdłuższy ciąg słów tekstu usuniętych w wyrównaniu słów (podobne formy liczą się jako trafienie)."""
    n, m = len(ref), len(hyp)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        D[i][0] = i
    for j in range(1, m + 1):
        D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (not similar(ref[i - 1], hyp[j - 1])))
    i, j, run, best = n, m, 0, 0
    while i > 0:
        if j > 0 and D[i][j] == D[i - 1][j - 1] + (not similar(ref[i - 1], hyp[j - 1])):
            lost = not similar(ref[i - 1], hyp[j - 1])
            i, j = i - 1, j - 1
        elif j > 0 and D[i][j] == D[i][j - 1] + 1:
            j -= 1
            continue
        else:
            lost = True
            i -= 1
        run = run + 1 if lost else 0
        best = max(best, run)
    return best


def lost_chars(ref, hyp):
    """Najdłuższy ciąg znaków tekstu usuniętych w wyrównaniu bez spacji. Odporny na inny podział na słowa w ASR
    (scalone albo rozdzielone wyrazy), który w wyrównaniu słów wygląda jak zgubione słowa."""
    a, b = ''.join(ref), ''.join(hyp)
    n, m = len(a), len(b)
    D = [list(range(m + 1))] + [[i] + [0] * m for i in range(1, n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    i, j, run, best = n, m, 0, 0
    while i > 0:
        if j > 0 and D[i][j] == D[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            run, i, j = 0, i - 1, j - 1
        elif j > 0 and D[i][j] == D[i][j - 1] + 1:
            j -= 1
        else:
            run, i = run + 1, i - 1
            best = max(best, run)
    return best


def tail_cut(ref, hyp):
    """Ostatnie słowo tekstu nie występuje w końcówce transkrypcji. Krótkie słowo („i”) musi się zgadzać dokładnie (D43)."""
    if not ref:
        return False
    last = ref[-1]
    return last not in hyp[-3:] if len(last) <= 2 else not any(similar(last, h) or h.endswith(last) for h in hyp[-4:])


def speech_end(y, sr=16000):
    """(poziom mowy w ostatnich 30 ms wobec głośnej mowy, cisza do końca pliku w s). Na M1: naturalny koniec opada
    do ok. 0,04 przy 0,14 s ciszy, a mowa urwana na granicy wygenerowanego fragmentu kończy się ponad 0,08 przy 0,1 s."""
    import librosa
    import numpy as np
    speech, (_, end) = librosa.effects.trim(y, top_db=40, frame_length=256, hop_length=64)
    frame = int(0.03 * sr)
    if len(speech) < 6 * frame:
        return 0.0, 1.0
    rms = librosa.feature.rms(y=speech, frame_length=frame, hop_length=frame // 2, center=False)[0]
    return round(float(rms[-1] / (np.percentile(rms, 90) + 1e-9)), 3), round((len(y) - end) / sr, 3)


def longest_pause(y, sr=16000):
    """Najdłuższa cisza między odcinkami mowy (s)."""
    import librosa
    spans = librosa.effects.split(y, top_db=35, frame_length=512, hop_length=128)
    return round(max(((b[0] - a[1]) / sr for a, b in zip(spans, spans[1:])), default=0.0), 2)


def expected_cps(speed, engine='omnivoice'):
    return (ELEVEN_CPS if engine == 'elevenlabs' else REF_CPS) * (speed or 1.0)


def text_checks(text, hyp):
    if hyp is None:     # szybka ocena bez ASR (D96): tylko reguły akustyczne
        return {'cer': 0.0, 'tail_cut': False, 'missing': 0, 'lost': 0}
    ref_w, hyp_w = words(text), words(hyp)
    ref_c, hyp_c = ' '.join(ref_w), ' '.join(hyp_w)
    missing = missing_run(ref_w, hyp_w)
    return {'cer': round(distance(ref_c, hyp_c) / max(1, len(ref_c)), 3), 'tail_cut': tail_cut(ref_w, hyp_w),
            'missing': missing, 'lost': lost_chars(ref_w, hyp_w) if missing >= 2 else 0}


class Scorer:
    def __init__(self, refs, fp32=False, asr=True):
        import numpy as np
        import torch
        from huggingface_hub import hf_hub_download
        from transformers import pipeline
        from chatterbox.models.voice_encoder import VoiceEncoder
        os.environ.setdefault('HF_HOME', paths.HF_HOME)
        self.np = np
        # fp32: GTX 1650 Ti liczy fp16 kilka razy wolniej (jak OmniVoice, lektor.synth); fp16 zostaje domyślne (D96)
        self.asr = pipeline('automatic-speech-recognition', model=ASR_MODEL, dtype=torch.float32 if fp32 else torch.float16,
                            device='cuda') if asr else None     # bez ASR: barwa na CPU, reguły akustyczne (D96)
        self.ve = VoiceEncoder()
        self.ve.load_state_dict(torch.load(hf_hub_download('ResembleAI/chatterbox', 've.pt'), map_location='cpu',
                                           weights_only=True))
        self.ve.eval()
        self.refs = {v: self.embed(self.load(os.path.join(paths.ROOT, r['wav']))) for v, r in refs.items()}
        self.refs.update({v: self.embed(self.load(os.path.join(paths.ROOT, r['wav']))) for v, r in eleven.refs().items()})

    @staticmethod
    def load(path):
        import librosa
        return librosa.load(path, sr=16000)[0]

    def embed(self, y):
        e = self.ve.embeds_from_wavs([y], sample_rate=16000)[0]
        return e / self.np.linalg.norm(e)

    def __call__(self, path, text, voice, speed, engine='omnivoice'):
        """Barwa głosu ElevenLabs wobec jego nagrania z oceny E11, tempo wobec naturalnego tempa silnika."""
        import librosa
        y = self.load(path)
        speech = librosa.effects.trim(y, top_db=40)[0].size / 16000 if y.size > 1600 else y.size / 16000
        long_form = {'return_timestamps': True} if y.size > ASR_WINDOW_S * 16000 else {}    # Whisper bez tego odrzuca nagranie
        if self.asr is None:
            hyp = None
        else:
            hyp = '' if speech < MIN_SPEECH_S else self.asr(   # Whisper na ciszy zmyśla zdanie
                {'raw': y, 'sampling_rate': 16000}, generate_kwargs={'language': 'polish', 'task': 'transcribe'}, **long_form)['text']
        out = {'asr': None if hyp is None else hyp.strip(), **text_checks(text, hyp), 'speech_s': round(speech, 2),
               'cps': round(len(text) / max(speech, 0.05), 1),
               'cps_ratio': round(len(text) / max(speech, 0.05) / expected_cps(speed, engine), 2)}
        ref = self.refs.get(ref_key(voice, engine))
        out['sim'] = round(float(self.embed(y) @ ref), 3) if speech >= 1.5 and ref is not None else None
        out['end_rms'], out['end_gap'] = speech_end(y)
        out['pause'] = longest_pause(y)
        if ends_with_vowel(text) and speech >= MIN_SPEECH_S:
            out['end_vowel_ms'], out['end_vowel_db'] = final_vowel(y)
        if self.asr is not None and (ends_with_ellipsis(text) or has_mid_ellipsis(text)) and speech >= MIN_SPEECH_S:
            out.update(self.last_word(y, text))
        return out

    def last_word(self, y, text):
        """E22: wielokropek na końcu (czas, rozciągnięcie, ton i głośność ostatniego słowa) i w środku kwestii
        (najmniejsze rozciągnięcie słowa przed nim) z drugiego przebiegu Whispera ze znacznikami słów."""
        long_form = {'return_timestamps': 'word'}
        o = self.asr({'raw': y, 'sampling_rate': 16000}, generate_kwargs={'language': 'polish', 'task': 'transcribe'},
                     **long_form)
        ch = o.get('chunks', [])
        mid = mid_ellipses(ch, text)
        out = {'mid_stretch': min(mid) if mid else None}
        if not ends_with_ellipsis(text):
            return out
        return {**out, 'last_word_s': last_word_s(ch, text), 'last_word_stretch': last_word_stretch(ch, text),
                'last_word_tone': end_tone(ch, text), 'last_word_rise': last_word_rise(y, ch, text)}


def ref_key(voice, engine):
    """Klucz referencji barwy i mediany barwy: głos OmniVoice albo 'elevenlabs:<głos>'."""
    return voice if engine == 'omnivoice' else eleven.REF_PREFIX + voice


QUICK = 'evals_quick.jsonl'     # ocena bez ASR (D96): zapas dla fragmentów bez pełnej oceny


def load_evals(name='evals.jsonl'):
    p = os.path.join(paths.AUDIO, name)
    out = {}
    if os.path.exists(p):
        for line in open(p, encoding='utf-8'):
            r = json.loads(line)
            out[r['fragment'], r['take']] = r
    return out


def evaluate(acts=None, fp32=False, asr=True, until=None, later=(), groups=None):
    """acts: tylko fragmenty z tych części gry (lektor.progress.in_acts, wydanie częściowe D96). asr=False: szybka
    ocena bez Whispera do evals_quick.jsonl. until: czas (epoch), po którym ocena kończy się po bieżącym podejściu.
    W m3 kolejność to najpierw pierwsze podejścia w kolejności gry, potem pozostałe podejścia bohaterów. later: grupy
    na koniec kolejki (misje już rozegrane w zapisie gry, D96)."""
    import time
    con = db.connect(paths.DB)
    texts = {r['id']: r['text'] for r in con.execute('SELECT id, text FROM fragments')}
    refs = json.load(open(os.path.join(paths.REFS, 'refs.json'), encoding='utf-8'))
    name = 'evals.jsonl' if asr else QUICK
    done = load_evals(name)
    todo = [t for k, t in load_state().items() if k not in done and t['fragment'] in texts]
    if acts:
        from . import progress
        keep = progress.in_acts(con, acts)
        todo = [t for t in todo if t['fragment'] in keep]
    if groups:
        from . import progress
        keep = progress.in_groups(con, groups)
        todo = [t for t in todo if t['fragment'] in keep]
    if paths.base() == 'm3':
        from . import progress
        pkg = progress.packages(con)
        def first(t):   # 0: ponowne podejście, 1: pierwsze podejście, 2: pozostałe podejścia bohaterów
            extra = t['take'] > (D.ELEVEN_TAKE0 + 1 if D.take_engine(t['take']) == 'elevenlabs' else takes_for(t['voice']))
            return 0 if extra else 1 if t['take'] in (1, D.ELEVEN_TAKE0 + 1) else 2
        todo.sort(key=lambda t: (first(t), pkg.get(t['fragment'], 'system') in later,
                                 progress.rank(pkg.get(t['fragment'], 'system')), t['fragment'], t['take']))
    print('do oceny: %d podejść%s' % (len(todo), '' if asr else ' (bez ASR)'), file=sys.stderr, flush=True)
    if not todo:
        return
    score = Scorer(refs, fp32, asr)
    t0 = time.perf_counter()
    with open(os.path.join(paths.AUDIO, name), 'a', encoding='utf-8') as log:
        for n, t in enumerate(todo, 1):
            if until and time.time() > until:
                print('limit czasu: ocenione %d z %d' % (n - 1, len(todo)), file=sys.stderr, flush=True)
                break
            r = {'fragment': t['fragment'], 'take': t['take'], 'voice': t['voice'], 'speed': t['speed'], 'chars': t['chars'],
                 **score(take_path(t['fragment'], t['take']), texts[t['fragment']], t['voice'], t['speed'],
                         D.take_engine(t['take']))}
            log.write(json.dumps(r, ensure_ascii=False) + '\n')
            log.flush()
            if n % 50 == 0:
                per = (time.perf_counter() - t0) / n
                print('ocena %d/%d, %.1f s na podejście, zostało ok. %.1f h' % (n, len(todo), per, per * (len(todo) - n) / 3600),
                      file=sys.stderr, flush=True)


def vowel_cut(e):
    """E22: końcowa samogłoska zgubiona albo mocno wyciszona (final_vowel)."""
    ms, db = e.get('end_vowel_ms'), e.get('end_vowel_db')
    return ms is not None and (ms < END_VOWEL_MIN_MS or db is not None and db < END_VOWEL_MIN_DB)


def problems(e, sim_median):
    """Powody odrzucenia podejścia (pusta lista: zaakceptowane)."""
    if e['speech_s'] < MIN_SPEECH_S:
        return ['cisza']
    out = []
    if e['cer'] > (MAX_CER if e['chars'] >= SHORT else MAX_CER_SHORT):
        out.append('cer')
    if e['tail_cut'] or (e.get('end_rms', 0) >= END_RMS and e.get('end_gap', 1) <= END_GAP):
        out.append('koncowka')
    if e['lost'] >= MAX_LOST:
        out.append('zgubiony_fragment')
    med = sim_median.get(ref_key(e['voice'], D.take_engine(e.get('take', 1))), 0.0)
    if e['sim'] is not None and e['speech_s'] >= SIM_MIN_S and e['sim'] < med - SIM_DROP:
        out.append('barwa')
    if e['chars'] >= 15 and not CPS_RANGE[0] <= e['cps_ratio'] <= CPS_RANGE[1]:
        out.append('tempo')
    if e.get('pause', 0) > MAX_PAUSE:
        out.append('pauza')
    if ellipsis_faults(e):
        out.append('wielokropek')       # E22: ostatnie słowo przed wielokropkiem bez zawieszenia głosu (wzór ElevenLabs)
    return out


def load_rejected():
    """E21 (D115): podejścia odrzucone w odsłuchu, {fragment: [podejścia]} z rejected.json wydania. Select daje im
    uwagę 'odsluch', więc wybiera inne podejście i zleca ponowne, jak przy uwadze automatu."""
    p = os.path.join(paths.AUDIO, 'rejected.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def own_engine(e):
    """Podejście pochodzi z silnika, który czyta ten głos (D80)."""
    return D.take_engine(e['take']) == D.engine(e['voice'])


def select():
    """choice.json: wybrane podejście każdego fragmentu; retake.json: fragmenty bez zaakceptowanego podejścia,
    które nie miały jeszcze ponownego podejścia (po nim trafiają na listę odsłuchu)."""
    import statistics
    con = db.connect(paths.DB)
    texts = {r['id']: r['text'] for r in con.execute('SELECT id, text FROM fragments')}
    evals = {k: e for k, e in load_evals().items() if e['fragment'] in texts}   # bez fragmentów usuniętych z bazy
    for k, e in load_evals(QUICK).items():   # podejście bez pełnej oceny: ocena bez ASR (D96)
        if e['fragment'] in texts and k not in evals:
            evals[k] = e
    by_frag = {}
    for e in evals.values():    # reguły tekstowe liczone od nowa z zapisanej transkrypcji (bez ponownego ASR)
        e.update(text_checks(texts[e['fragment']], e['asr']))
        by_frag.setdefault(e['fragment'], []).append(e)
    for fid, es in by_frag.items():
        by_frag[fid] = [e for e in es if own_engine(e)] or es
    sims = {}
    for es in by_frag.values():
        for e in es:
            if e['sim'] is not None and e['speech_s'] >= SIM_MIN_S:
                sims.setdefault(ref_key(e['voice'], D.take_engine(e['take'])), []).append(e['sim'])
    sim_median = {v: statistics.median(s) for v, s in sims.items()}
    choice, retake = {}, {}
    rejected = load_rejected()
    for fid, es in by_frag.items():
        for e in es:
            e['problems'] = problems(e, sim_median) + (['odsluch'] if e['take'] in rejected.get(fid, ()) else [])
        # Przy tych samych uwagach wygrywa podejście sprawdzone Whisperem (D96).
        # Podejście odrzucone w odsłuchu przegrywa z każdym innym (D116). Przy tym samym CER wygrywa wyraźna samogłoska
        # na końcu kwestii (E22, vowel_cut), a przed nią mniej uwag kontroli wielokropka (ellipsis_faults).
        best = min(es, key=lambda e: ('odsluch' in e['problems'], len(e['problems']) > 0, e.get('asr') is None, round(e['cer'] / 0.02),
                                      len(ellipsis_faults(e)), vowel_cut(e), -(e['sim'] or 0), e['take']))
        choice[fid] = {'take': best['take'], 'voice': best['voice'], 'speed': best['speed'], 'problems': best['problems'],
                       'cer': best['cer'], 'sim': best['sim'], 'cps': best['cps'], 'takes': len(es),
                       'asr': best.get('asr') is not None}
        if best['problems'] and own_engine(best) and len(es) < takes_for(best['voice']) + RETAKES:
            speed = best['speed']
            if {'koncowka', 'wielokropek'} & set(best['problems']):     # wolniej, ale nie szybciej niż głos ze stylem wolniejszym od 0,9
                s = speed or 1.0
                speed = round(max(min(0.9, s), s - RETAKE_SLOWER), 2)
            retake[fid] = [max(e['take'] for e in es) + 1, speed]
    for fid, c in inherited().items():     # fragmenty z poprzedniego wydania zostają takie, jak je wybrano
        if fid in texts and (own_engine(c) or fid not in choice):
            choice[fid] = c
            retake.pop(fid, None)
    json.dump(choice, open(os.path.join(paths.AUDIO, 'choice.json'), 'w', encoding='utf-8'), indent=1)
    json.dump(retake, open(os.path.join(paths.AUDIO, 'retake.json'), 'w', encoding='utf-8'), indent=1)
    reasons = {}
    for c in choice.values():
        for p in c['problems']:
            reasons[p] = reasons.get(p, 0) + 1
    bad = sum(1 for c in choice.values() if c['problems'])
    print('fragmenty: %d, zaakceptowane: %d, odrzucone: %d %s, do ponownego podejścia: %d; mediany barwy: %s' % (
        len(choice), len(choice) - bad, bad, reasons, len(retake),
        {v: round(m, 3) for v, m in sorted(sim_median.items())}), file=sys.stderr)
    return choice, retake
