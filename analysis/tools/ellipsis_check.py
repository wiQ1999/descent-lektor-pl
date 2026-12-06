"""E22 (D120): kontrola kwestii zakończonych wielokropkiem w gotowych podejściach.

Wielokropek na końcu kwestii ma przeciągnięte ostatnie słowo. Urwane albo zgubione słowo („…wydaje mi się, że…”
bez „że”, „rozprawić się z…” bez „z”) wykrywa czas ostatniego słowa ze znaczników słów Whispera
(`evaluate.last_word_s`, próg `ELLIPSIS_MIN_S`). Nowe podejścia sprawdza już `evaluate`; ten skrypt dopisuje
pomiar do ocen starszych podejść (ten sam wpis w evals.jsonl z polem `last_word_s`), więc `select` daje im uwagę
„wielokropek” i zleca ponowne podejście wolniej, jak przy uciętej końcówce.

  .venv/Scripts/python -I analysis/tools/ellipsis_check.py --release m4 [--engine omnivoice|elevenlabs]
      [--chosen] [--limit N] [--report plik.json] [--dry-run]

Po przebiegu: `select`, potem `generate --retake` (OmniVoice), `evaluate`, `select`, `finalize`. Ponowne podejścia
ElevenLabs są płatne (`eleven --retake`), więc dla nich tylko raport, chyba że użytkownik zgodzi się na koszt.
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
    texts = {r['id']: r['text'] for r in con.execute('SELECT id, text FROM fragments') if E.ends_with_ellipsis(r['text'])}
    evals = E.load_evals()
    chosen = json.load(open(os.path.join(paths.AUDIO, 'choice.json'), encoding='utf-8')) if a.chosen else None
    todo = [e for (fid, take), e in evals.items() if fid in texts and 'last_word_s' not in e and e.get('asr') is not None
            and (not a.engine or D.take_engine(take) == a.engine) and (chosen is None or chosen.get(fid, {}).get('take') == take)]
    todo = todo[:a.limit] if a.limit else todo
    print('do sprawdzenia: %d podejść (%d fragmentów z wielokropkiem na końcu)' % (len(todo), len(texts)), file=sys.stderr, flush=True)
    if not todo:
        return
    refs = json.load(open(os.path.join(paths.REFS, 'refs.json'), encoding='utf-8'))
    score = E.Scorer(refs, fp32=True)
    out = []
    with open(os.devnull if a.dry_run else os.path.join(paths.AUDIO, 'evals.jsonl'), 'a', encoding='utf-8') as log:
        for n, e in enumerate(todo, 1):
            y = score.load(take_path(e['fragment'], e['take']))
            r = dict(e, last_word_s=score.last_word(y, texts[e['fragment']]))
            log.write(json.dumps(r, ensure_ascii=False) + '\n')
            log.flush()
            out.append({k: r[k] for k in ('fragment', 'take', 'voice', 'last_word_s')})
            if n % 50 == 0:
                print('%d/%d' % (n, len(todo)), file=sys.stderr, flush=True)
    bad = [r for r in out if r['last_word_s'] < E.ELLIPSIS_MIN_S]
    print('poniżej %.2f s: %d z %d podejść' % (E.ELLIPSIS_MIN_S, len(bad), len(out)))
    if a.report:
        json.dump(out, open(a.report, 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
