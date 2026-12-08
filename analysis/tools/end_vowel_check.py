"""E22 (D120): kontrola zgubionej albo wyciszonej samogłoski na końcu kwestii w gotowych podejściach.

Whisper dopisuje zgubioną końcówkę z kontekstu („Frest” -> „Frestu”), więc ocena tekstu jej nie widzi. Pomiar na samym
nagraniu (`evaluate.final_vowel`): końcowy odcinek mowy o małej liczbie przejść przez zero (samogłoska, nie „s” ani „t”)
ma trwać co najmniej `END_VOWEL_MIN_MS` i sięgać `END_VOWEL_MIN_DB` wobec mediany mowy. Nowe podejścia mierzy już
`evaluate`; ten skrypt dopisuje pomiar do ocen starszych podejść (ten sam wpis w evals.jsonl z polami `end_vowel_*`).
Reguła myli się zbyt często, by zlecać ponowne podejścia (odsłuch 24 oznaczonych: 4 trafne, D120), więc `select` używa
jej tylko przy wyborze spośród kilku podejść o tym samym CER. Bez Whispera, na CPU.

  .venv/Scripts/python -I analysis/tools/end_vowel_check.py --release m4 [--engine omnivoice|elevenlabs] [--chosen]
      [--report plik.json] [--dry-run]

"""
import argparse
import json
import os
import sys

from lektor import db, paths
from lektor import direction as D
from lektor import evaluate as E
from lektor.synth import take_path


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--release', default='m4')
    ap.add_argument('--engine', choices=['omnivoice', 'elevenlabs'])
    ap.add_argument('--chosen', action='store_true', help='tylko podejścia wybrane w choice.json')
    ap.add_argument('--dry-run', action='store_true', help='tylko pomiar i raport, bez zapisu do evals.jsonl')
    ap.add_argument('--report', help='plik JSON z podejściami z uwagą')
    a = ap.parse_args()
    paths.use(a.release)
    con = db.connect(paths.DB)
    texts = {r['id']: r['text'] for r in con.execute('SELECT id, text FROM fragments') if E.ends_with_vowel(r['text'])}
    chosen = json.load(open(os.path.join(paths.AUDIO, 'choice.json'), encoding='utf-8')) if a.chosen else None
    todo = [e for (fid, take), e in E.load_evals().items() if fid in texts and 'end_vowel_ms' not in e
            and e.get('speech_s', 0) >= E.MIN_SPEECH_S and (not a.engine or D.take_engine(take) == a.engine)
            and (chosen is None or chosen.get(fid, {}).get('take') == take)]
    print('do sprawdzenia: %d podejść (%d fragmentów kończy się samogłoską)' % (len(todo), len(texts)), file=sys.stderr, flush=True)
    import librosa
    bad = []
    with open(os.devnull if a.dry_run else os.path.join(paths.AUDIO, 'evals.jsonl'), 'a', encoding='utf-8') as log:
        for n, e in enumerate(todo, 1):
            y, _ = librosa.load(take_path(e['fragment'], e['take']), sr=16000)
            ms, dbv = E.final_vowel(y)
            r = dict(e, end_vowel_ms=ms, end_vowel_db=dbv)
            log.write(json.dumps(r, ensure_ascii=False) + '\n')
            if E.vowel_cut(r):
                bad.append({k: r.get(k) for k in ('fragment', 'take', 'voice', 'end_vowel_ms', 'end_vowel_db')})
            if n % 500 == 0:
                print('%d/%d' % (n, len(todo)), file=sys.stderr, flush=True)
    by = {}
    for b in bad:
        g = D.take_engine(b['take'])
        by[g] = by.get(g, 0) + 1
    print('zgubiona albo wyciszona samogłoska: %d z %d podejść (%s)' % (len(bad), len(todo), ', '.join('%s %d' % kv for kv in sorted(by.items()))))
    if a.report:
        json.dump(bad, open(a.report, 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
