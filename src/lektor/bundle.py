"""Folder paczki Descent-Lektor-PL dla Windows i Maca (E6, D57–D60).

  python -I -m lektor bundle --platform win|mac [--dev] [--out DIR]

Pełna paczka (analysis/work/dist/<platform>/Descent-Lektor-PL + zip obok) ma wszystko, czego potrzeba w grze:
plugin, Doorstop, Python 3.12 z bibliotekami companiona, część pakietu lektor, bazę i audio, instrukcję
i pliki do dwukliku.

Części wspólne obu systemów (plugin, pakiet lektor, baza, audio, licencje, ustawienia) powstają raz
w analysis/work/dist/wspolne/, a paczka systemu dostaje je twardymi dowiązaniami (audio nie leży na dysku dwa razy;
ustawienia.toml jest kopią, bo gracz go zmienia). Do tego dochodzą Doorstop, Python, skrypty systemu i instrukcja
przycięta do systemu (bloki <!-- win --> i <!-- mac --> w docs/INSTRUKCJA.md). Pobrania (Doorstop, Python, koła) mają przypięte sumy SHA-256 (pins.toml,
requirements-<platform>.txt). Koła instaluje uv, tylko przy budowie: na komputerze z grą uv nie jest potrzebny.

--dev buduje analysis/work/dev-bundle: plugin z builda, Doorstop, skrypty i ustawienia ze ścieżkami do bazy
i audio w repozytorium oraz z Pythonem z .venv (test W1). Ponowna budowa podmienia pliki, ale zostawia stan
instalacji (stan/), dzienniki (logs/) i zmienione ustawienia.

Paczka zawiera audio, więc powstaje w analysis/work/ (ignorowane w Git). Gotowe paczki idą do GitHub Releases (D76).
"""
import filecmp
import hashlib
import json
import os
import shutil
import stat
import subprocess
import tarfile
import time
import tomllib
import urllib.parse
import urllib.request
import zipfile

from . import paths

NAME = 'Descent-Lektor-PL'
SCOPES = {'m1': 'M1 (prolog i Q1)', 'm2': 'M2 (prolog, Q1, Q6–Q8, wydarzenia kampanii, podróże aktu 1, miasto)',
          'm3': 'M3 (akt 1 z wydarzeniami, podróżami i miastem; akt 2 w kolejnym wydaniu, D96)',
          't1': 'test Q1–Q2 (E16, D101): głosy postaci w oknach narratora, jedno tempo narratora, okno ataku',
          'm4': 'cała gra: akt 1, akt 2 i części wspólne (D107, D120): głosy postaci w oknach narratora, '
                'jedno tempo narratora, okno ataku, własne głosy mówców bez imienia'}
SRC = os.path.join(paths.ROOT, 'src', 'bundle')
PLUGIN_BIN = os.path.join(paths.ROOT, 'build', 'plugin', 'LektorPL.Loader', 'bin', 'Release')
PLUGIN_FILES = ('LektorPL.Loader.dll', 'LektorPL.Core.dll')
CACHE = os.path.join(paths.WORK, 'bin')
DEV = os.path.join(paths.WORK, 'dev-bundle')
DIST = os.path.join(paths.WORK, 'dist')
GUIDE = os.path.join(paths.ROOT, 'docs', 'INSTRUKCJA.md')
COMMON = os.path.join(DIST, 'wspolne')
PLATFORMS = ('win', 'mac')
# E10: licencja projektu (pkt 3 wymaga jej w każdej kopii) i uznanie autorstwa modeli i programów w paczce
NOTICES = (os.path.join(paths.ROOT, 'LICENSE.md'), os.path.join(SRC, 'UZNANIE_AUTORSTWA.md'))
LICENSES = 'licencje'
LEKTOR = ('__init__.py', 'normalize.py', 'paths.py', 'companion/__init__.py', 'companion/__main__.py',
          'companion/app.py', 'companion/config.py', 'companion/control.py', 'companion/director.py', 'companion/library.py',
          'companion/player.py', 'companion/discord.py')     # companion bez modułów E2 i E3
UV_PLATFORM = {'win': 'x86_64-pc-windows-msvc', 'mac': 'aarch64-apple-darwin'}
# site-packages względem folderu paczki: Windows od razu, Mac po rozpakowaniu Pythona przez Zainstaluj.command
SITE = {'win': ('python', 'Lib', 'site-packages'), 'mac': ('python', 'lib', 'python3.12', 'site-packages')}
# Części Pythona zbędne companionowi: Tcl/Tk, IDLE, pip, nagłówki i biblioteki do kompilacji (ok. 30 MB)
TRIM_WIN = ('tcl', 'include', 'libs', 'Scripts', 'Lib/idlelib', 'Lib/tkinter', 'Lib/turtledemo', 'Lib/ensurepip',
            'Lib/test', 'Lib/site-packages/pip', 'DLLs/_tkinter.pyd', 'DLLs/tcl86t.dll', 'DLLs/tk86t.dll')
CRLF = ('.cmd', '.ps1')        # skrypty Windows
BOM = ('.ps1',)                # PowerShell 5.1 bez BOM czyta plik jako ANSI
EXEC = ('.command', '.sh')     # prawa wykonywania na Macu
STORED = ('.wav', '.gz', '.flac', '.opus')       # bez kompresji w zipie (i tak nie zyskują)
AUDIO_EXT, AUDIO_CACHE = '.opus', 'opus96'
OPUS_LEVEL = 0.645     # compression_level libsndfile: ok. 96 kb/s dla mowy mono 24 kHz (D118, analysis/tools/opus_samples.py)
LOCAL = ('logs', 'stan')       # dzienniki i stan instalacji: tylko na komputerze gracza, poza zipem i częściami


def pins():
    with open(os.path.join(SRC, 'pins.toml'), 'rb') as fh:
        return tomllib.load(fh)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def fetch(pin):
    """Plik z cache analysis/work/bin/<dir>/ (pobrany, gdy go brak) o sumie z pins.toml."""
    path = os.path.join(CACHE, pin['dir'], urllib.parse.unquote(pin['url'].rsplit('/', 1)[1]))
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        curl = shutil.which('curl')     # magazyn certyfikatów systemu; Python z uv go na Windows nie widzi
        if curl:
            subprocess.run([curl, '-sSfL', '-o', path + '.part', pin['url']], check=True)
        else:
            with urllib.request.urlopen(pin['url']) as r, open(path + '.part', 'wb') as fh:
                shutil.copyfileobj(r, fh)
        os.replace(path + '.part', path)
    got = sha256(path)
    if got != pin['sha256']:
        raise SystemExit('Zła suma SHA-256 %s: %s' % (path, got))
    return path


def copy_loader(platform, dest):
    pin = pins()['doorstop'][platform]
    out = os.path.join(dest, 'loader')
    os.makedirs(out, exist_ok=True)
    with zipfile.ZipFile(fetch(pin)) as z:
        for name in pin['files']:
            with z.open(name) as src, open(os.path.join(out, name.rsplit('/', 1)[1]), 'wb') as fh:
                shutil.copyfileobj(src, fh)
        if pin.get('license'):
            os.makedirs(os.path.join(dest, LICENSES), exist_ok=True)
            with z.open(pin['license']) as src, open(os.path.join(dest, LICENSES, 'doorstop-LICENSE.txt'), 'wb') as fh:
                shutil.copyfileobj(src, fh)


def copy_plugin(dest):
    out = os.path.join(dest, 'plugin')
    os.makedirs(out, exist_ok=True)
    for name in PLUGIN_FILES:
        src = os.path.join(PLUGIN_BIN, name)
        if not os.path.exists(src):
            raise SystemExit('Brak %s. Zbuduj plugin: dotnet build src/plugin/Loader -c Release' % src)
        shutil.copy2(src, out)


def copy_scripts(platform, dest):
    """Szablony z src/bundle/<platform>/ z końcami linii wymaganymi przez system."""
    root = os.path.join(SRC, platform)
    for base, _, files in os.walk(root):
        for name in files:
            src = os.path.join(base, name)
            dst = os.path.join(dest, os.path.relpath(src, root))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(src, 'rb') as fh:
                data = fh.read().replace(b'\r\n', b'\n')
            if data.startswith(b'\xef\xbb\xbf'):
                data = data[3:]
            ext = os.path.splitext(name)[1].lower()
            if ext in CRLF:
                data = data.replace(b'\n', b'\r\n')
            if ext in BOM:
                data = b'\xef\xbb\xbf' + data
            with open(dst, 'wb') as fh:
                fh.write(data)


def copy_python(platform, dest):
    """Python 3.12 z bibliotekami companiona; zwraca katalog, do którego trafiły biblioteki."""
    archive = fetch(pins()['python'][platform])
    if platform == 'win':
        with tarfile.open(archive) as t:
            t.extractall(dest, filter='data')       # katalog python/ z python.exe
        site = os.path.join(dest, *SITE['win'])
        for rel in TRIM_WIN:
            path = os.path.join(dest, 'python', *rel.split('/'))
            if os.path.isdir(path):
                shutil.rmtree(path)
            elif os.path.exists(path):
                os.remove(path)
        for name in os.listdir(site):
            if name.startswith('pip-') and name.endswith('.dist-info'):
                shutil.rmtree(os.path.join(site, name))
    else:
        os.makedirs(os.path.join(dest, 'python'), exist_ok=True)
        shutil.copy2(archive, os.path.join(dest, 'python', 'python.tar.gz'))
        site = os.path.join(dest, 'python', 'site-packages')    # Zainstaluj.command przenosi je do SITE['mac']
    os.makedirs(site, exist_ok=True)
    uv = shutil.which('uv')
    if not uv:
        raise SystemExit('Budowa paczki potrzebuje uv (instaluje koła dla wybranego systemu).')
    subprocess.run([uv, 'pip', 'install', '-q', '--target', site, '--python-platform', UV_PLATFORM[platform],
                    '--python-version', '3.12', '--require-hashes', '--only-binary', ':all:', '--no-deps',
                    '-r', os.path.join(SRC, 'requirements-%s.txt' % platform)], check=True)
    shutil.rmtree(os.path.join(site, 'bin'), ignore_errors=True)   # f2py i podobne: zbędne
    # Folder paczki na sys.path, żeby `-m lektor.companion` znalazł lektor/ (działa też z -I).
    with open(os.path.join(site, 'lektor-pl.pth'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('/'.join(['..'] * len(SITE[platform])) + '\n')
    return site


def copy_lektor(dest):
    src = os.path.join(paths.ROOT, 'src', 'lektor')
    for rel in LEKTOR:
        dst = os.path.join(dest, 'lektor', rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(src, rel), dst)


def write_webhook(dest):
    """Adres webhooka kanału zgłoszeń z .env.discord.local (E23, D121) obok modułu wysyłki; bez niego wysyłka jest wyłączona."""
    from .companion import discord
    url = os.environ.get(discord.ENV, '').strip() or discord.dev_url(os.path.join(paths.ROOT, discord.DEV_FILE))
    if not url.startswith(discord.PREFIXES):
        print('Uwaga: brak adresu webhooka w %s, paczka bez wysyłki zgłoszeń na Discord.' % discord.DEV_FILE)
        return False
    with open(os.path.join(dest, 'lektor', 'companion', discord.FILE), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(url + '\n')
    return True


def copy_data(dest):
    """Baza wydania i audio z manifestu (tylko pliki, które manifest wskazuje).

    Audio idzie w Ogg Opus 96 kb/s (D118): ok. 43% rozmiaru FLAC, więc zip paczki mieści się w limicie 2 GiB na plik
    w GitHub Releases, a w odsłuchu nie słychać różnicy wobec FLAC (wcześniej FLAC, D96). Companion czyta Opus przez
    soundfile (libsndfile 1.2) tak samo jak WAV. Kopie leżą w audio/<wydanie>/opus96 i powstają od nowa tylko po zmianie
    pliku końcowego."""
    import numpy as np
    import soundfile as sf
    out = os.path.join(dest, 'dane')
    os.makedirs(out, exist_ok=True)
    shutil.copy2(paths.DB, os.path.join(out, paths.RELEASE + '.sqlite'))
    with open(os.path.join(paths.AUDIO, 'manifest.json'), encoding='utf-8') as fh:
        manifest = json.load(fh)
    cache = os.path.join(paths.AUDIO, AUDIO_CACHE)
    os.makedirs(cache, exist_ok=True)
    for m in manifest['fragments'].values():
        src = os.path.join(paths.AUDIO, m['file'])
        name = os.path.splitext(os.path.basename(m['file']))[0] + AUDIO_EXT
        enc = os.path.join(cache, name)
        if not os.path.exists(enc) or os.path.getmtime(enc) < os.path.getmtime(src):
            y, sr = sf.read(src, dtype='int16')
            if not len(y):          # Opus bez próbek jest nieczytelny (FLAC go przyjmował): jedna próbka ciszy
                y = np.zeros(1, dtype='int16')
            sf.write(enc + '.tmp', y, sr, format='OGG', subtype='OPUS', compression_level=OPUS_LEVEL)
            os.replace(enc + '.tmp', enc)
        m['file'] = 'final/' + name
        dst = os.path.join(out, m['file'])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        link(enc, dst)
    with open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8') as fh:
        json.dump(manifest, fh, indent=1)
    return len(manifest['fragments'])


def settings_text(dev):
    with open(os.path.join(SRC, 'ustawienia.toml'), encoding='utf-8') as fh:
        text = fh.read()
    slash = lambda p: p.replace(os.sep, '/')
    if dev:
        python = os.path.join(paths.ROOT, '.venv', 'Scripts', 'python.exe')
        values = {'@DB@': slash(paths.DB), '@AUDIO@': slash(paths.AUDIO),
                  '@PYTHON@': "python = '%s'    # tryb deweloperski: Python z .venv" % slash(python)}
    else:
        values = {'@DB@': 'dane/%s.sqlite' % paths.RELEASE, '@AUDIO@': 'dane', '@PYTHON@': ''}
    for k, v in values.items():
        text = text.replace(k, v)
    return text.rstrip('\n') + '\n'


def keep_settings(path, dev):
    """Paczka deweloperska zachowuje zmienione ustawienia, o ile wskazują bazę budowanego wydania."""
    if not dev or not os.path.exists(path):
        return False
    with open(path, encoding='utf-8') as fh:
        return paths.DB.replace(os.sep, '/') in fh.read()


def version_text(platform, fragments):
    git = lambda *a: subprocess.run(['git', '-C', paths.ROOT, *a], capture_output=True, text=True).stdout.strip()
    commit = git('rev-parse', '--short', 'HEAD') + (' (zmiany niezatwierdzone)' if git('status', '--porcelain', '--untracked-files=no') else '')
    core = subprocess.run(['git', '-C', paths.ROOT, 'show', 'HEAD:src/plugin/Core/Bootstrap.cs'], capture_output=True, text=True).stdout
    plugin = next((ln.split('"')[1] for ln in core.splitlines() if 'const string Version' in ln), '?')
    return ('Lektor PL dla Descent: Legends of the Dark\n'
            'system: %s\nplugin: %s\nzakres: %s, %d fragmentów audio\nzbudowano: %s, commit %s\n'
            % ({'win': 'Windows', 'mac': 'macOS (Apple Silicon)'}[platform], plugin, SCOPES[paths.RELEASE], fragments,
               time.strftime('%Y-%m-%d %H:%M'), commit))


def link(src, dst):
    """Twarde dowiązanie (ten sam plik bez drugiej kopii na dysku), a gdy się nie da, kopia."""
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def guide_text(platform):
    """Instrukcja dla systemu: bez bloków <!-- inny --> ... <!-- /inny --> i bez samych znaczników."""
    with open(GUIDE, encoding='utf-8') as fh:
        lines = fh.read().split('\n')
    out, skip = [], None
    for line in lines:
        tag = line.strip()
        if skip:
            if tag == '<!-- /%s -->' % skip:
                skip = None
            continue
        other = [p for p in PLATFORMS if p != platform and tag == '<!-- %s -->' % p]
        if other:
            skip = other[0]
        elif tag not in ['<!-- %s -->' % platform, '<!-- /%s -->' % platform]:
            out.append(line)
    text = '\n'.join(out)
    while '\n\n\n' in text:
        text = text.replace('\n\n\n', '\n\n')
    return text


def build_common(common):
    """Pliki wspólne obu systemów; zwraca liczbę fragmentów audio.

    Budowa idzie do folderu obok i przechodzi do common tylko ze zmianami: niezmieniony plik zostaje tym samym plikiem,
    więc paczki win i mac zbudowane po kolei dowiązują te same pliki."""
    new = common + '.nowy'
    if os.path.exists(new):
        shutil.rmtree(new)
    os.makedirs(new)
    copy_plugin(new)
    copy_lektor(new)
    write_webhook(new)
    fragments = copy_data(new)
    for path in NOTICES:
        shutil.copy2(path, new)
    with open(os.path.join(new, 'ustawienia.toml'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(settings_text(False))
    os.makedirs(common, exist_ok=True)
    fresh = set(files_of(new))
    for rel in files_of(common):
        if rel not in fresh:
            os.remove(os.path.join(common, *rel.split('/')))
    for rel in fresh:
        src, dst = os.path.join(new, *rel.split('/')), os.path.join(common, *rel.split('/'))
        if os.path.exists(dst) and (os.path.samefile(src, dst) or filecmp.cmp(src, dst, shallow=False)):
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        os.replace(src, dst)
    shutil.rmtree(new)
    return fragments


def link_common(common, dest):
    for rel in files_of(common):
        dst = os.path.join(dest, *rel.split('/'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if rel == 'ustawienia.toml':
            shutil.copy2(os.path.join(common, rel), dst)
        else:
            link(os.path.join(common, *rel.split('/')), dst)


def files_of(dest):
    out = []
    for base, dirs, files in os.walk(dest):
        dirs.sort()
        for name in sorted(files):
            out.append(os.path.relpath(os.path.join(base, name), dest).replace(os.sep, '/'))
    return out


def write_zip(dest, path):
    """Zip z folderem paczki; pliki .command i .sh z prawem wykonywania (Mac), nazwy w UTF-8."""
    with zipfile.ZipFile(path + '.part', 'w') as z:
        for rel in files_of(dest):
            if rel.split('/', 1)[0] in LOCAL:
                continue
            full = os.path.join(dest, rel)
            info = zipfile.ZipInfo('%s/%s' % (NAME, rel), time.localtime(os.path.getmtime(full))[:6])
            info.create_system = 3
            mode = 0o755 if os.path.splitext(rel)[1] in EXEC else 0o644
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_STORED if os.path.splitext(rel)[1] in STORED else zipfile.ZIP_DEFLATED
            with open(full, 'rb') as src, z.open(info, 'w') as fh:
                shutil.copyfileobj(src, fh, 1 << 20)
        for folder in ('logs/',):
            info = zipfile.ZipInfo('%s/%s' % (NAME, folder))
            info.create_system = 3
            info.external_attr = (stat.S_IFDIR | 0o755) << 16 | 0x10
            z.writestr(info, b'')
    os.replace(path + '.part', path)
    return path


def clean(dest):
    """Czyści folder paczki poza stanem instalacji i dziennikami: gra może być zainstalowana z tego folderu."""
    for name in os.listdir(dest):
        path = os.path.join(dest, name)
        if name in LOCAL:
            continue
        if os.path.isdir(path):
            shutil.rmtree(path)
        else:
            os.remove(path)


def build(platform='win', dev=False, out=None, common=None):
    if platform not in PLATFORMS:
        raise SystemExit('Nieznany system: %s' % platform)
    dest = out or (DEV if dev else os.path.join(DIST, platform, NAME))
    if not dev and os.path.exists(dest):
        clean(dest)
    os.makedirs(os.path.join(dest, 'logs'), exist_ok=True)
    if dev:
        copy_plugin(dest)
        copy_loader(platform, dest)
        copy_scripts(platform, dest)
        settings = os.path.join(dest, 'ustawienia.toml')
        if not keep_settings(settings, dev):
            with open(settings, 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(settings_text(dev))
        return dest
    common = common or (os.path.join(os.path.dirname(out), 'wspolne') if out else COMMON)
    fragments = build_common(common)
    link_common(common, dest)
    copy_loader(platform, dest)
    copy_scripts(platform, dest)
    copy_python(platform, dest)
    with open(os.path.join(dest, 'INSTRUKCJA.md'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(guide_text(platform))
    with open(os.path.join(dest, 'wersja.txt'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(version_text(platform, fragments))
    if out is None:
        write_zip(dest, os.path.join(DIST, '%s-%s.zip' % (NAME, platform)))
    return dest
