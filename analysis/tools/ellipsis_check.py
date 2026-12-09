"""E22 (D120): kontrola wielokropka w gotowych podejściach (na końcu i w środku kwestii).

Wielokropek to zawieszony głos: wzorem są podejścia ElevenLabs. Reguły na znacznikach słów Whispera
(`evaluate.ellipsis_faults`):
- urwane: ostatnie słowo krótsze niż `ELLIPSIS_MIN_S`, niesłyszalne albo z dodatkowym słowem po nim (`last_word_s`);
- pośpiech: czas na literę ostatniego słowa wobec mediany pozostałych słów poniżej `ELLIPSIS_MIN_STRETCH`
  (`last_word_stretch`);
- intonacja: Whisper stawia po ostatnim słowie przecinek, nic albo pytajnik czy wykrzyknik, których tekst nie ma,
  czyli fraza brzmi na urwaną w pół albo na pytanie (`last_word_tone`);
- głośniej: druga połowa ostatniego słowa głośniejsza od pierwszej o ponad `ELLIPSIS_MAX_RISE_DB` (`last_word_rise`);
- środek: słowo przed wielokropkiem w środku kwestii rozciągnięte mniej niż `ELLIPSIS_MID_MIN_STRETCH` (`mid_stretch`,
  najmniejsze w kwestii).
Nowe podejścia sprawdza już `evaluate`; ten skrypt dopisuje pomiar do ocen starszych podejść (ten sam wpis
w evals.jsonl z polami `last_word_*` i `mid_stretch`), więc `select` daje im uwagę „wielokropek” i zleca ponowne podejście wolniej,
jak przy uciętej końcówce. Przed ponownymi podejściami mierzymy wszystkie podejścia (bez --chosen): podejście bez
pomiaru nie ma uwagi, więc select wybrałby je zamiast nowego.

  .venv/Scripts/python -I analysis/tools/ellipsis_check.py --release m4 [--engine omnivoice|elevenlabs]
      [--chosen] [--limit N] [--report plik.json] [--dry-run]

Po przebiegu: `select`, potem `generate --retake` (OmniVoice), `evaluate`, `select`, `finalize`. Ponowne podejścia
ElevenLabs są płatne (`eleven --retake`), więc dla nich tylko raport, chyba że użytkownik zgodzi się na koszt.
"""
import argparse
from collections import Counter
import json
import os
import sys

from lektor import db, paths
from lektor import direction as D
from lektor import evaluate as E
from lektor.synth import take_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--release', default='m4')
    ap.add_argument('--engine', choices=('omnivoice', 'elevenlabs'))
    ap.add_argument('--chosen', action='store_true', help='tylko podejścia wybrane w choice.json')
    ap.add_argument('--limit', type=int)
    ap.add_argument('--dry-run', action='store_true', help='tylko pomiar i raport, bez zapisu do evals.jsonl')
    ap.add_argument('--report', help='plik JSON z wynikiem (fragment, podejście, głos, czas ostatniego słowa)')
    a = ap.parse_args()
    paths.use(a.release)
    con = db.connect(paths.DB)
    texts = {r['id']: r['text'] for r in con.execute('SELECT id, text FROM fragments')
             if E.ends_with_ellipsis(r['text']) or E.has_mid_ellipsis(r['text'])}
    evals = E.load_evals()
    chosen = json.load(open(os.path.join(paths.AUDIO, 'choice.json'), encoding='utf-8')) if a.chosen else None
    todo = [e for (fid, take), e in evals.items() if fid in texts and 'mid_stretch' not in e and e.get('asr') is not None
            and (not a.engine or D.take_engine(take) == a.engine) and (chosen is None or chosen.get(fid, {}).get('take') == take)]
    todo = todo[:a.limit] if a.limit else todo
    print('do sprawdzenia: %d podejść (%d fragmentów z wielokropkiem)' % (len(todo), len(texts)), file=sys.stderr, flush=True)
    if not todo:
        return
    refs = json.load(open(os.path.join(paths.REFS, 'refs.json'), encoding='utf-8'))
    score = E.Scorer(refs, fp32=True)
    out = []
    with open(os.devnull if a.dry_run else os.path.join(paths.AUDIO, 'evals.jsonl'), 'a', encoding='utf-8') as log:
        for n, e in enumerate(todo, 1):
            y = score.load(take_path(e['fragment'], e['take']))
            r = dict(e, **score.last_word(y, texts[e['fragment']]))
            log.write(json.dumps(r, ensure_ascii=False) + '\n')
            log.flush()
            out.append(dict({k: r[k] for k in ('fragment', 'take', 'voice') if k in r},
                            **{k: v for k, v in r.items() if k.startswith(('last_word', 'mid_'))}, faults=E.ellipsis_faults(r)))
            if n % 50 == 0:
                print('%d/%d' % (n, len(todo)), file=sys.stderr, flush=True)
    count = Counter(f for r in out for f in r['faults'])
    print('z uwagą: %d z %d podejść (%s)' % (sum(1 for r in out if r['faults']), len(out),
                                            ', '.join('%s %d' % kv for kv in count.most_common())))
    if a.report:
        json.dump(out, open(a.report, 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
