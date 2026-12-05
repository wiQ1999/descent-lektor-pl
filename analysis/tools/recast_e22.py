"""E22: wybór nowych głosów ElevenLabs dla Laurel, L'trand i Veta (D115) i strona odsłuchu z całą obsadą.

Opisy projektów w analysis/tools/voice_designs_e22.json (z portretu postaci, D41). Podglądy robi MCP ElevenLabs
(`text_to_voice`, skill `elevenlabs`; koszt zapisuje hook): jeden opis daje trzy podglądy, które czytają ten sam
fragment postaci z bazy m4 (krok `texts`). Wynik każdego opisu idzie do osobnego katalogu
analysis/work/elevenlabs/audio/e22/<głos>/<litera>/.

Strona: na górze głosy do zmiany (Levirax w wybranym już głosie `levirax_e`, Laurel, L'trand, Veta) po dwa fragmenty,
potem kandydaci z wyborem, a na dole po jednym fragmencie każdego pozostałego głosu gry (próbki jak w cast_sheet.py:
gotowe audio paczki m4).

    .venv/Scripts/python -I analysis/tools/recast_e22.py plan [--voices laurel] [--only a b]   # szacunek kredytów
    .venv/Scripts/python -I analysis/tools/recast_e22.py texts PLIK      # teksty podglądów do pliku dla MCP
    (MCP text_to_voice: opis z JSON, tekst z PLIK, output_directory .../e22/<głos>/<litera>)
    .venv/Scripts/python -I analysis/tools/recast_e22.py score      # automat E3 (Whisper fp32, GPU), barwa wobec obsady
    .venv/Scripts/python -I analysis/tools/recast_e22.py page
Runda 2 (Levirax i Delphyndra, voice_designs_e22_r2.json): te same kroki z `--round 2`, strona w e22_recast/r2/.

Wyniki: analysis/work/compare/e22_recast/ (strona, próbki) i analysis/work/elevenlabs/audio/e22/ (podglądy).
"""
import argparse
import html
import json
import os
import shutil
import sys
import time

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
sys.path.insert(0, os.path.join(TOOLS, '..', '..', 'src'))
from lektor import db, paths  # noqa: E402

paths.use('m4')
import cast_sheet as C  # noqa: E402

ROUND = int(sys.argv[sys.argv.index('--round') + 1]) if '--round' in sys.argv else 1
_DATA = json.load(open(os.path.join(TOOLS, 'voice_designs_e22%s.json' % ('' if ROUND == 1 else '_r%d' % ROUND)),
                       encoding='utf-8'))
DESIGNS = {k: v for k, v in _DATA.items() if not k.startswith('_')}
# Karty na górze strony: (postać, głos próbek, opis); runda 2 podaje je w pliku opisów (`_top`).
TOP = tuple(tuple(x) for x in _DATA['_top']) if '_top' in _DATA else (
    ('levirax', 'levirax_e', 'Levirax: wybrany głos ElevenLabs (akt 1, D116); w akcie 2 obecnie stary klon OmniVoice'),
    ('laurel', 'laurel', None), ('ltrand', 'ltrand', None), ('veta', 'veta', None))
TITLE = {1: "E22: wybór głosów Laurel, L'trand i Veta", 2: 'E22 runda 2: wybór głosów Leviraxa i Delphyndry',
         3: 'E22 runda 3: Levirax i Delphyndra jak stary głos Delphyndry, z oddechem',
         4: 'E22 runda 4: Levirax i Delphyndra, nowe profile bez efektów'}
OUT = os.path.join(paths.WORK, 'compare', 'e22_recast', *(['r%d' % ROUND] if ROUND > 1 else []))
EL_DIR = os.path.join(paths.WORK, 'elevenlabs', 'audio', 'e22')
DESIGN_CHARS = (100, 1000)
RATE = 1.0          # text_to_voice: 1 kredyt na znak tekstu podglądu (E9, E11, D78)


def design_text(con, voice):
    """Fragment postaci do podglądu: najdłuższy z bazy m4 (100–1000 znaków), przy krótszych dwa kolejne fragmenty kwestii."""
    rows = con.execute('SELECT id, text, chars FROM fragments WHERE voice = ? ORDER BY chars DESC, id', (voice,)).fetchall()
    if rows and rows[0]['chars'] >= DESIGN_CHARS[0]:
        return rows[0]['id'], rows[0]['text']
    for key, in con.execute('SELECT DISTINCT key FROM segments WHERE voice = ? ORDER BY key', (voice,)):
        parts = [r['text'] for r in con.execute(
            'SELECT text FROM segments WHERE key = ? AND voice = ? AND text IS NOT NULL ORDER BY idx', (key, voice))]
        text = ' '.join(parts)
        if DESIGN_CHARS[0] <= len(text) <= DESIGN_CHARS[1]:
            return key, text
    raise SystemExit('%s: brak fragmentu na podgląd (100–1000 znaków)' % voice)


def load_state():
    """Podglądy z MCP: analysis/work/elevenlabs/audio/e22/<głos>/<litera>/voice_design_<id>_<czas>.mp3."""
    state = {}
    for v, d in DESIGNS.items():
        for letter, desc in d['el'].items():
            folder = os.path.join(EL_DIR, v, letter)
            files = sorted(f for f in os.listdir(folder) if f.startswith('voice_design_')) if os.path.isdir(folder) else []
            if files:
                state.setdefault(v, {})[letter] = {'desc': desc, 'previews': [
                    {'id': '%s%d' % (letter.upper(), i), 'generated_voice_id': f[len('voice_design_'):].split('_')[0],
                     'file': os.path.join(letter, f)} for i, f in enumerate(files, 1)]}
    return state


def plan(con, voices, only):
    total = 0
    for v in voices:
        _, text = design_text(con, v)
        n = len(DESIGNS[v]['el']) if not only else len([x for x in only if x in DESIGNS[v]['el']])
        total += n * len(text)
        print('%s: %d opisy × %d znaków = %d kr.' % (v, n, len(text), round(n * len(text) * RATE)))
    print('razem: %d kr. (text_to_voice, 3 podglądy na opis)' % round(total * RATE))
    return total


def texts(con, out):
    """Teksty podglądów do pliku (dla wywołań MCP text_to_voice), bez wypisywania na konsolę."""
    data = {v: dict(zip(('fragment', 'text'), design_text(con, v))) for v in DESIGNS}
    json.dump(data, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%s: %s' % (out, ', '.join('%s %d zn.' % (v, len(d['text'])) for v, d in data.items())))


def score(con):
    """Automat E3 na podglądach: CER i końcówka (Whisper fp32), tempo, F0 i dwa najbliższe barwą głosy obsady."""
    import librosa
    import numpy as np
    from lektor import evaluate
    refs = json.load(open(os.path.join(paths.REFS, 'refs.json'), encoding='utf-8'))
    scorer = evaluate.Scorer(refs, fp32=True)
    out = {}
    for v, letters in load_state().items():
        _, text = design_text(con, v)
        for g in letters.values():
            for p in g['previews']:
                path = os.path.join(EL_DIR, v, p['file'])
                r = scorer(path, text, v, 1.0, engine='elevenlabs')
                y = scorer.load(path)
                e = scorer.embed(y)
                near = sorted(((float(e @ ref), n) for n, ref in scorer.refs.items() if n != v), reverse=True)[:2]
                f0 = librosa.yin(y, fmin=70, fmax=500, sr=16000)
                voiced = f0[librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0][:len(f0)] > 0.01]
                row = {k: (float(r[k]) if isinstance(r[k], np.floating) else r[k]) for k in ('cer', 'tail_cut', 'cps_ratio', 'seconds') if k in r}
                row['f0'] = round(float(np.median(voiced))) if len(voiced) else None
                row['near'] = [(n, round(s, 2)) for s, n in near]
                if 'delphyndra' in scorer.refs:     # runda 2–3: wzorem smoczego brzmienia jest stary głos Delphyndry
                    row['delph'] = round(float(e @ scorer.refs['delphyndra']), 2)
                out[os.path.basename(p['file'])] = row
                print(v, p['id'], {k: row[k] for k in ('cer', 'tail_cut', 'f0')}, row['near'], flush=True)
    sp = os.path.join(EL_DIR, 'scores.json')
    old = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else {}
    json.dump(dict(old, **out), open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


PAGE = '''<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root {{ --bg:#fafaf8; --card:#fff; --fg:#1d1d1b; --muted:#6b6b66; --line:#e4e2dc; --accent:#8a3b12; --mark:#fff1e6; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#18181a; --card:#222225; --fg:#ececea; --muted:#a3a39d; --line:#34343a; --accent:#f0a46c; --mark:#3a2a1f; }} }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--fg); font:15px/1.5 system-ui, sans-serif; }}
header {{ position:sticky; top:0; z-index:2; background:var(--bg); border-bottom:1px solid var(--line); padding:12px 16px; }}
header h1 {{ margin:0 0 4px; font-size:20px; }}
header p {{ margin:0; color:var(--muted); font-size:13px; }}
.bar {{ display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-top:8px; }}
button {{ font:inherit; padding:6px 12px; border:1px solid var(--line); background:var(--card); color:var(--fg); border-radius:6px; cursor:pointer; }}
button.primary {{ background:var(--accent); color:#fff; border-color:var(--accent); }}
nav a {{ color:var(--accent); font-size:13px; margin-right:10px; }}
main {{ max-width:1100px; margin:0 auto; padding:8px 16px 48px; }}
h2 {{ font-size:18px; margin:28px 0 8px; }}
h3 {{ font-size:15px; margin:16px 0 6px; }}
.card {{ display:grid; grid-template-columns:120px 1fr; gap:14px; background:var(--card); border:1px solid var(--line); border-radius:8px; padding:12px; margin:10px 0; }}
.card.small {{ grid-template-columns:64px 1fr; padding:8px 12px; margin:6px 0; }}
.pic {{ width:120px; height:120px; border-radius:6px; background:var(--line); display:flex; align-items:center; justify-content:center; color:var(--muted); font-size:12px; text-align:center; overflow:hidden; }}
.small .pic {{ width:64px; height:64px; font-size:10px; }}
.pic img {{ width:100%; height:100%; object-fit:cover; object-position:top; }}
.name {{ font-weight:600; font-size:16px; }}
code {{ font-size:12px; color:var(--muted); }}
.meta {{ color:var(--muted); font-size:12px; }}
.note {{ color:var(--accent); font-size:13px; }}
.sample {{ border-top:1px dashed var(--line); padding-top:6px; margin-top:6px; }}
.sample q {{ display:block; font-size:13px; margin-bottom:4px; }}
audio {{ width:100%; max-width:420px; height:32px; }}
.desc {{ font-size:13px; margin:2px 0 6px; }}
.opts {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(300px, 1fr)); gap:6px 14px; }}
.opt {{ border:1px solid var(--line); border-radius:6px; padding:6px 8px; }}
.opt.sel {{ background:var(--mark); border-color:var(--accent); }}
.opt label {{ font-weight:600; cursor:pointer; }}
.pick {{ display:flex; gap:14px; flex-wrap:wrap; margin-top:8px; font-size:14px; }}
textarea {{ width:100%; font:inherit; font-size:13px; margin-top:6px; padding:4px 6px; border:1px solid var(--line); border-radius:6px; background:var(--card); color:var(--fg); }}
#out {{ display:none; width:100%; height:120px; margin-top:8px; }}
@media (max-width:600px) {{ .card {{ grid-template-columns:1fr; }} }}
</style></head><body>
<header><h1>{title}</h1>
<p>{intro} ({stamp}). Wybierz jednego kandydata na postać albo „bez zmian” / „żaden nie pasuje”, dopisz uwagę, potem „Kopiuj wybór” i wklej do czatu.</p>
<div class="bar"><button class="primary" id="copy">Kopiuj wybór</button><span id="cnt" class="meta"></span></div>
<nav>{nav}</nav>
<textarea id="out" readonly></textarea></header>
<main>{body}</main>
<script>
const KEY = 'e22-r{round}-{key}';
let state = {{}};
try {{ state = JSON.parse(localStorage.getItem(KEY) || '{{}}'); }} catch (e) {{}}
function save() {{ try {{ localStorage.setItem(KEY, JSON.stringify(state)); }} catch (e) {{}} count(); }}
function count() {{ const n = Object.values(state).filter(s => s.pick).length; document.getElementById('cnt').textContent = 'wybrano: ' + n + ' z {n_choice}'; }}
document.querySelectorAll('.choice').forEach(box => {{
  const v = box.dataset.voice, ta = box.querySelector('textarea'), s = state[v] || {{}};
  ta.value = s.note || '';
  const mark = () => box.querySelectorAll('.opt').forEach(o => o.classList.toggle('sel', !!o.querySelector('input:checked')));
  box.querySelectorAll('input[type=radio]').forEach(r => {{
    r.checked = r.value === s.pick;
    r.addEventListener('change', () => {{ state[v] = {{...(state[v] || {{}}), pick: r.value}}; mark(); save(); }});
  }});
  ta.addEventListener('input', () => {{ state[v] = {{...(state[v] || {{}}), note: ta.value}}; save(); }});
  mark();
}});
document.querySelectorAll('audio').forEach(a => a.addEventListener('play', () => document.querySelectorAll('audio').forEach(b => {{ if (b !== a) b.pause(); }})));
document.getElementById('copy').addEventListener('click', () => {{
  const lines = [...document.querySelectorAll('.choice')].map(b => {{ const s = state[b.dataset.voice] || {{}};
    return '- ' + b.dataset.voice + ': ' + (s.pick || 'brak wyboru') + (s.note ? ' (' + s.note.trim() + ')' : ''); }});
  const text = 'E22 wybór:\\n' + lines.join('\\n');
  const out = document.getElementById('out'); out.style.display = 'block'; out.value = text; out.select();
  try {{ navigator.clipboard.writeText(text); }} catch (e) {{}}
}});
count();
</script></body></html>
'''


def chosen_previews():
    """Głosy z nowym profilem E22 (znacznik D120 w direction.ELEVEN_RECAST): {głos: plik podglądu}."""
    import glob
    from lektor import direction as D
    out = {}
    for v, (vid, tag) in D.ELEVEN_RECAST.items():
        files = glob.glob(os.path.join(EL_DIR, v, '*', 'voice_design_%s_*.mp3' % vid)) if tag == 'D120' else []
        if files:
            out[v] = files[0]
    return out


def pic(voice, pics):
    v = voice if voice in pics else C.SHARED_PORTRAIT.get(voice) if C.SHARED_PORTRAIT.get(voice) in pics else None
    return '<img src="portraits/%s.png" alt="Portret: %s" loading="lazy">' % (v, html.escape(voice)) if v else 'brak portretu'


def sample_html(voice, s, n):
    e = html.escape
    return ('<div class="sample"><q>%s</q><audio controls preload="none" src="samples/%s_%d.wav"></audio>'
            '<div class="meta"><code>%s</code> · %.1f s</div></div>') % (e(s['text']), e(voice), n, e(s['key']), s['seconds'])


def copy_samples(picked, voices_n):
    import soundfile as sf
    from lektor import finalize
    shutil.rmtree(os.path.join(OUT, 'samples'), ignore_errors=True)
    os.makedirs(os.path.join(OUT, 'samples'), exist_ok=True)
    for v, n in voices_n.items():
        for i, s in enumerate(picked.get(v, [])[:n], 1):
            dst = os.path.join(OUT, 'samples', '%s_%d.wav' % (v, i))
            if s.get('final'):
                shutil.copyfile(s['path'], dst)
            else:
                y, sr = sf.read(s['path'], dtype='float32')
                sf.write(dst, finalize.level(finalize.trim(y, sr), sr)[0], sr, subtype='PCM_16')


def portraits():
    src = os.path.join(paths.WORK, 'compare', 'm4_cast', 'portraits')
    dst = os.path.join(OUT, 'portraits')
    if os.path.isdir(src):
        shutil.copytree(src, dst, dirs_exist_ok=True)
        return {f[:-4] for f in os.listdir(dst) if f.endswith('.png')}
    return C.portraits(dst)


def page(con):
    e = html.escape
    desc, _ = C.descriptions()
    refs = json.load(open(os.path.join(paths.REFS, 'refs.json'), encoding='utf-8'))
    picked, count, _, _, _ = C.samples(con, [1, 2, 3])
    pics = portraits()
    top_voices = {sv for _, sv, _ in TOP}
    copy_samples(picked, {v: (2 if v in top_voices else 1) for v in count})
    state = load_state()
    sp = os.path.join(EL_DIR, 'scores.json')
    scores = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else {}
    body, nav = '<h2 id="top">Głosy do zmiany: obecne brzmienie</h2>', '<a href="#top">Do zmiany</a>'
    for v, sv, label in TOP:
        d = DESIGNS.get(v, {})
        note = '<div class="note">Uwaga z odsłuchu: %s</div>' % e(d['note']) if d.get('note') else ''
        body += ('<div class="card" id="v-%s"><div class="pic">%s</div><div><span class="name">%s</span> <span class="meta">%s</span>'
                 '<div class="desc">%s</div>%s%s</div></div>') % (
            e(sv), pic(v, pics), e(sv), e(label or 'ElevenLabs eleven_v4, obecny profil'), e(d.get('brief') or desc.get(v, '')), note,
            ''.join(sample_html(sv, s, i) for i, s in enumerate(picked.get(sv, [])[:2], 1)))
    body += '<h2 id="cand">Kandydaci</h2>'
    nav += '<a href="#cand">Kandydaci</a>'
    n_choice = 0
    for v, d in DESIGNS.items():
        n_choice += 1
        body += '<div class="card choice" data-voice="%s"><div class="pic">%s</div><div><span class="name">%s</span>' % (e(v), pic(v, pics), e(v))
        body += '<div class="note">%s</div>' % e(d['note'])
        near = ', '.join('<a href="#v-%s">%s</a>' % (e(n), e(n)) for n in d.get('near', []))
        body += '<div class="meta">Porównaj z: %s</div>' % near
        got = state.get(v, {})
        if not got:
            body += '<p class="meta">Kandydaci jeszcze niewygenerowani.</p>'
        for letter, text in d['el'].items():
            g = got.get(letter)
            body += '<h3>Opis %s</h3><div class="desc">%s</div>' % (letter.upper(), e(text))
            if not g:
                continue
            body += '<div class="opts">'
            os.makedirs(os.path.join(OUT, 'eleven'), exist_ok=True)
            for p in g['previews']:
                shutil.copyfile(os.path.join(EL_DIR, v, p['file']), os.path.join(OUT, 'eleven', '%s_%s.mp3' % (v, p['id'])))
                score = scores.get(p['file'].replace(os.sep, '/').split('/')[-1], {})
                meta = ''
                if score:
                    meta = 'CER %.3f%s · F0 %s Hz · najbliżej: %s' % (
                        score['cer'], ' · ucięta końcówka' if score.get('tail_cut') else '', score.get('f0') or '?',
                        ', '.join('%s %.2f' % (n.split(':')[-1], s) for n, s in score.get('near', [])))
                    if ROUND > 1 and score.get('delph') is not None:
                        meta += ' · barwa wobec starej Delphyndry %.2f' % score['delph']
                body += ('<div class="opt"><label><input type="radio" name="%s" value="%s"> %s</label>'
                         '<audio controls preload="none" src="eleven/%s_%s.mp3"></audio><div class="meta">%s</div></div>') % (
                    e(v), p['id'], p['id'], e(v), p['id'], e(meta))
            body += '</div>'
        body += ('<div class="pick"><label><input type="radio" name="%s" value="bez zmian"> bez zmian</label>'
                 '<label><input type="radio" name="%s" value="żaden nie pasuje"> żaden nie pasuje</label></div>'
                 '<textarea placeholder="Uwaga do postaci albo kandydata"></textarea></div></div>') % (e(v), e(v))
    chosen = chosen_previews()
    body += '<h2 id="all">Pozostałe głosy gry: po jednym fragmencie</h2>'
    nav += '<a href="#all">Pozostałe głosy</a>'
    by_sec = {}
    for v in count:
        if v in top_voices or v in DESIGNS or v in ('levirax', 'levirax_e'):
            continue
        by_sec.setdefault(C.section(v, refs), []).append(v)
    for sid, title in C.SECTIONS:
        vs = sorted(by_sec.get(sid, ()), key=lambda x: (-count[x], x))
        if not vs:
            continue
        body += '<h3>%s (%d)</h3>' % (e(title), len(vs))
        for v in vs:
            s = picked.get(v, [])[:1]
            new = chosen.get(v)
            if new:     # głos wybrany we wcześniejszej rundzie E22: podgląd nowego profilu zamiast starego audio
                os.makedirs(os.path.join(OUT, 'eleven'), exist_ok=True)
                shutil.copyfile(new, os.path.join(OUT, 'eleven', '%s_wybrany.mp3' % v))
                smp = ('<div class="sample"><audio controls preload="none" src="eleven/%s_wybrany.mp3"></audio>'
                       '<div class="meta">nowy profil wybrany w E22 (podgląd projektu)</div></div>') % e(v)
            else:
                smp = sample_html(v, s[0], 1) if s else '<div class="meta">brak audio</div>'
            body += ('<div class="card small" id="v-%s"><div class="pic">%s</div><div><span class="name">%s</span> '
                     '<span class="meta">%s</span>%s</div></div>') % (e(v), pic(v, pics), e(v), e(desc.get(v, '')), smp)
    n_prev = sum(len(g['previews']) for x in state.values() for g in x.values())
    intro = 'Kandydaci: %d podglądów ElevenLabs; pozostałe głosy z gotowego audio paczki m4' % n_prev
    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(PAGE.format(title=TITLE[ROUND], round=ROUND, intro=intro, stamp=time.strftime('%Y-%m-%d %H:%M'), key=int(time.time()), nav=nav, body=body,
                            n_choice=n_choice))
    print('głosy: %d (pozostałe %d), podglądy: %d' % (len(count), sum(len(x) for x in by_sec.values()), n_prev))
    print(os.path.join(OUT, 'index.html'))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('step', choices=('plan', 'texts', 'score', 'page'))
    ap.add_argument('out', nargs='?', help='plik dla kroku texts')
    ap.add_argument('--voices', nargs='*', default=list(DESIGNS))
    ap.add_argument('--only', nargs='*', help='litery opisów (a b c)')
    ap.add_argument('--round', type=int, default=1, help="1: Laurel, L'trand, Veta; 2: Levirax i Delphyndra")
    a = ap.parse_args()
    con = db.connect(paths.DB)
    if a.step == 'plan':
        plan(con, a.voices, a.only)
    elif a.step == 'score':
        score(con)
    elif a.step == 'texts':
        texts(con, a.out or os.path.join(EL_DIR, 'texts.json'))
    else:
        os.makedirs(OUT, exist_ok=True)
        page(con)


if __name__ == '__main__':
    main()
