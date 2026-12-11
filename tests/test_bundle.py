import hashlib
import io
import os
import tomllib
import zipfile

import pytest

from lektor import bundle as B
from lektor.companion import config as C


NOTICES = ['LICENSE.md', 'UZNANIE_AUTORSTWA.md', 'licencje/doorstop-LICENSE.txt']    # E10


@pytest.fixture
def fake(tmp_path, monkeypatch):
    """Plugin z builda i Doorstop z cache zastąpione małymi plikami w katalogu tymczasowym."""
    bin_dir = tmp_path / 'bin'
    bin_dir.mkdir()
    for name in B.PLUGIN_FILES:
        (bin_dir / name).write_bytes(b'MZ' + name.encode())
    monkeypatch.setattr(B, 'PLUGIN_BIN', str(bin_dir))
    monkeypatch.setattr(B, 'write_webhook', lambda dest: False)       # adres webhooka sprawdza test_discord
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr('x86/winhttp.dll', b'doorstop x86')
        z.writestr('x86/.doorstop_version', b'4.6.0')
        z.writestr('x64/winhttp.dll', b'doorstop x64')
        z.writestr('LICENSE', b'LGPL 2.1')
    data = buf.getvalue()
    (tmp_path / 'doorstop.zip').write_bytes(data)
    pin = {'url': 'https://example.invalid/doorstop.zip', 'sha256': hashlib.sha256(data).hexdigest(),
           'dir': 'doorstop', 'files': ['x86/winhttp.dll', 'x86/.doorstop_version'], 'license': 'LICENSE'}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        z.writestr('universal/libdoorstop.dylib', b'doorstop universal')
        z.writestr('universal/.doorstop_version', b'4.6.0')
        z.writestr('LICENSE', b'LGPL 2.1')
    mac_data = buf.getvalue()
    mac = {'url': 'https://example.invalid/doorstop-mac.zip', 'sha256': hashlib.sha256(mac_data).hexdigest(),
           'dir': 'doorstop', 'files': ['universal/libdoorstop.dylib', 'universal/.doorstop_version'], 'license': 'LICENSE'}
    monkeypatch.setattr(B, 'pins', lambda: {'doorstop': {'win': pin, 'mac': mac}})
    monkeypatch.setattr(B, 'CACHE', str(tmp_path))
    (tmp_path / 'doorstop').mkdir()
    (tmp_path / 'doorstop' / 'doorstop.zip').write_bytes(data)
    (tmp_path / 'doorstop' / 'doorstop-mac.zip').write_bytes(mac_data)
    return tmp_path


def test_pins_have_sha256_for_every_download():
    pins = B.pins()
    assert set(pins) == {'doorstop', 'python'} and all(set(g) == {'win', 'mac'} for g in pins.values())
    for group in pins.values():
        for pin in group.values():
            assert len(pin['sha256']) == 64 and pin['url'].startswith('https://')
    assert all(pin['files'] for pin in pins['doorstop'].values())


def test_wheel_requirements_are_hashed_and_match_venv():
    from importlib.metadata import version
    for platform in ('win', 'mac'):
        text = open(os.path.join(B.SRC, 'requirements-%s.txt' % platform), encoding='utf-8').read()
        pinned = dict(line.split(' ')[0].split('==') for line in text.splitlines() if '==' in line)
        assert '--hash=sha256:' in text and set(pinned) >= {'numpy', 'sounddevice', 'soundfile'}
        assert all(pinned[p] == version(p) for p in ('numpy', 'sounddevice', 'soundfile'))


def test_bundle_lektor_subset_has_whole_companion():
    companion = {'companion/' + f for f in os.listdir(os.path.join(B.paths.ROOT, 'src', 'lektor', 'companion')) if f.endswith('.py')}
    assert companion <= set(B.LEKTOR)


def test_zip_keeps_exec_bits_and_utf8_names(tmp_path):
    dest = tmp_path / 'Descent-Lektor-PL'
    (dest / 'skrypty').mkdir(parents=True)
    (dest / 'Zainstaluj.command').write_text('#!/bin/bash\n', encoding='utf-8')
    (dest / 'Test dźwięku.command').write_text('#!/bin/bash\n', encoding='utf-8')
    (dest / 'skrypty' / 'start.sh').write_text('#!/bin/bash\n', encoding='utf-8')
    (dest / 'ustawienia.toml').write_text('volume = 1.0\n', encoding='utf-8')
    path = B.write_zip(str(dest), str(tmp_path / 'p.zip'))
    with zipfile.ZipFile(path) as z:
        modes = {i.filename: (i.external_attr >> 16) & 0o777 for i in z.infolist()}
        assert modes['Descent-Lektor-PL/Zainstaluj.command'] == 0o755 and modes['Descent-Lektor-PL/skrypty/start.sh'] == 0o755
        assert modes['Descent-Lektor-PL/ustawienia.toml'] == 0o644 and 'Descent-Lektor-PL/logs/' in modes
        assert z.getinfo('Descent-Lektor-PL/Test dźwięku.command').flag_bits & 0x800


def test_settings_template_is_valid_toml_with_relative_paths(tmp_path):
    text = B.settings_text(dev=False)
    cfg = tomllib.loads(text)
    assert cfg['db'] == 'dane/m1.sqlite' and cfg['plugin'] == {'autostart': True}
    assert cfg['podsumowanie'] == {'statystyki': True}
    assert set(cfg['toggles']) == set(C.TOGGLES) and '@' not in text
    f = tmp_path / 'paczka' / 'ustawienia.toml'
    f.parent.mkdir()
    f.write_text(text, encoding='utf-8')
    assert C.load(str(f))['audio'] == str(tmp_path / 'paczka' / 'dane')


def test_dev_settings_point_to_repository_and_venv():
    cfg = tomllib.loads(B.settings_text(dev=True))
    assert os.path.normpath(cfg['db']) == os.path.normpath(B.paths.DB)
    assert cfg['plugin']['python'].endswith('.venv/Scripts/python.exe')


def test_settings_with_bom_from_notepad_load(tmp_path):
    f = tmp_path / 'ustawienia.toml'
    f.write_bytes(b'\xef\xbb\xbf' + B.settings_text(dev=False).encode('utf-8'))
    assert C.load(str(f))['port'] == 47810


def test_win_bundle_layout_and_line_endings(fake, monkeypatch):
    monkeypatch.setattr(B, 'copy_python', lambda platform, dest: None)     # Python i audio sprawdza budowa paczki
    monkeypatch.setattr(B, 'copy_data', lambda dest: 0)
    dest = B.build('win', out=str(fake / 'out'))
    files = sorted(B.files_of(dest))
    assert files == sorted(['INSTRUKCJA.md', 'Odinstaluj.cmd', 'Test dźwięku.cmd', 'Zainstaluj.cmd',
                            'loader/.doorstop_version', 'loader/winhttp.dll',
                            'plugin/LektorPL.Core.dll', 'plugin/LektorPL.Loader.dll', 'skrypty/lektor.ps1',
                            'ustawienia.toml', 'wersja.txt'] + NOTICES + ['lektor/' + f for f in B.LEKTOR])
    assert open(os.path.join(dest, 'loader', 'winhttp.dll'), 'rb').read() == b'doorstop x86'
    cmd = open(os.path.join(dest, 'Zainstaluj.cmd'), 'rb').read()
    assert b'\r\n' in cmd and b'\n' not in cmd.replace(b'\r\n', b'')
    ps1 = open(os.path.join(dest, 'skrypty', 'lektor.ps1'), 'rb').read()
    assert ps1.startswith(b'\xef\xbb\xbf') and not ps1.startswith(b'\xef\xbb\xbf\xef\xbb\xbf')
    assert b'\n' not in ps1.replace(b'\r\n', b'')
    assert b'\r' not in open(os.path.join(dest, 'ustawienia.toml'), 'rb').read()


def test_mac_bundle_layout_and_unix_scripts(fake, monkeypatch):
    monkeypatch.setattr(B, 'copy_python', lambda platform, dest: None)
    monkeypatch.setattr(B, 'copy_data', lambda dest: 0)
    dest = B.build('mac', out=str(fake / 'out'))
    commands = ['Odinstaluj', 'Test dźwięku', 'Zainstaluj']
    assert sorted(B.files_of(dest)) == sorted(
        ['INSTRUKCJA.md', 'loader/.doorstop_version', 'loader/libdoorstop.dylib', 'plugin/LektorPL.Core.dll',
         'plugin/LektorPL.Loader.dll', 'skrypty/lektor.sh', 'skrypty/start.sh',
         'ustawienia.toml', 'wersja.txt'] + NOTICES + [c + '.command' for c in commands] + ['lektor/' + f for f in B.LEKTOR])
    for rel in [c + '.command' for c in commands] + ['skrypty/lektor.sh', 'skrypty/start.sh']:
        data = open(os.path.join(dest, rel), 'rb').read()
        assert data.startswith(b'#!/bin/bash\n') and b'\r' not in data, rel
    assert 'macOS' in open(os.path.join(dest, 'wersja.txt'), encoding='utf-8').read()


def test_dev_rebuild_keeps_state_logs_and_settings(fake):
    dest = str(fake / 'dev')
    B.build('win', dev=True, out=dest)
    os.makedirs(os.path.join(dest, 'stan'))
    for name, text in (('stan/instalacja.txt', 'game=x'), ('logs/hook-1.jsonl', '{}'), ('ustawienia.toml', 'volume = 0.5\n' + B.settings_text(True))):
        with open(os.path.join(dest, name), 'w', encoding='utf-8') as fh:
            fh.write(text)
    B.build('win', dev=True, out=dest)
    assert open(os.path.join(dest, 'ustawienia.toml'), encoding='utf-8').read().startswith('volume = 0.5\n')
    assert os.path.exists(os.path.join(dest, 'logs', 'hook-1.jsonl')) and os.path.exists(os.path.join(dest, 'stan', 'instalacja.txt'))


def test_release_rebuild_keeps_install_state_out_of_zip(tmp_path):
    dest = tmp_path / B.NAME
    (dest / 'stan').mkdir(parents=True)
    (dest / 'logs').mkdir()
    (dest / 'python').mkdir()
    (dest / 'stan' / 'instalacja.txt').write_text('x')
    (dest / 'logs' / 'hook.jsonl').write_text('x')
    (dest / 'python' / 'stary.py').write_text('x')
    (dest / 'wersja.txt').write_text('x')
    B.clean(str(dest))
    assert sorted(p.name for p in dest.iterdir()) == ['logs', 'stan']
    (dest / 'wersja.txt').write_text('x')
    B.write_zip(str(dest), str(tmp_path / 'p.zip'))
    with zipfile.ZipFile(tmp_path / 'p.zip') as z:
        assert sorted(z.namelist()) == [B.NAME + '/logs/', B.NAME + '/wersja.txt']


def test_bad_download_sum_stops_build(fake, monkeypatch):
    bad = dict(B.pins()['doorstop']['win'], sha256='0' * 64)
    monkeypatch.setattr(B, 'pins', lambda: {'doorstop': {'win': bad}})
    with pytest.raises(SystemExit, match='SHA-256'):
        B.build('win', dev=True, out=str(fake / 'out'))


def test_dev_settings_follow_release(tmp_path):
    from lektor import bundle, paths
    old = paths.RELEASE
    path = tmp_path / 'ustawienia.toml'
    try:
        paths.use('m1')
        path.write_text('db = "%s"' % paths.DB.replace('\\', '/'), encoding='utf-8')
        assert bundle.keep_settings(str(path), True)
        assert not bundle.keep_settings(str(path), False)
        paths.use('m2')
        assert not bundle.keep_settings(str(path), True)
    finally:
        paths.use(old)


def test_copy_data_writes_opus_and_manifest(tmp_path, monkeypatch):
    """Audio paczki w Ogg Opus 96 kb/s (D118): ta sama długość i częstotliwość, sygnał bliski oryginałowi, manifest wskazuje .opus."""
    import json as _json
    import numpy as np
    import soundfile as sf
    audio, dest = tmp_path / 'audio', tmp_path / 'paczka'
    (audio / 'final').mkdir(parents=True)
    y = (np.sin(np.linspace(0, 200, 2400)) * 8000).astype('int16')
    sf.write(audio / 'final' / 'abc.wav', y, 24000, subtype='PCM_16')
    (audio / 'manifest.json').write_text(_json.dumps({'sample_rate': 24000, 'fragments': {'abc': {'file': 'final/abc.wav'}}}),
                                         encoding='utf-8')
    db = tmp_path / 'm3.sqlite'
    db.write_bytes(b'')
    monkeypatch.setattr(B.paths, 'AUDIO', str(audio))
    monkeypatch.setattr(B.paths, 'DB', str(db))
    monkeypatch.setattr(B.paths, 'RELEASE', 'm3')
    assert B.copy_data(str(dest)) == 1
    m = _json.loads((dest / 'dane' / 'manifest.json').read_text(encoding='utf-8'))
    assert m['fragments']['abc']['file'] == 'final/abc.opus'
    back, sr = sf.read(dest / 'dane' / 'final' / 'abc.opus', dtype='int16')
    assert sr == 24000 and len(back) == len(y)
    assert np.corrcoef(back.astype(float), y.astype(float))[0, 1] > 0.99


def test_copy_data_empty_fragment_stays_readable(tmp_path, monkeypatch):
    """Fragment bez próbek (cisza po przycięciu) daje czytelny plik Opus z jedną próbką ciszy."""
    import json as _json
    import numpy as np
    import soundfile as sf
    audio, dest = tmp_path / 'audio', tmp_path / 'paczka'
    (audio / 'final').mkdir(parents=True)
    sf.write(audio / 'final' / 'pusty.wav', np.zeros(0, dtype='int16'), 24000, subtype='PCM_16')
    (audio / 'manifest.json').write_text(_json.dumps({'fragments': {'pusty': {'file': 'final/pusty.wav'}}}), encoding='utf-8')
    db = tmp_path / 'm4.sqlite'
    db.write_bytes(b'')
    monkeypatch.setattr(B.paths, 'AUDIO', str(audio))
    monkeypatch.setattr(B.paths, 'DB', str(db))
    monkeypatch.setattr(B.paths, 'RELEASE', 'm4')
    B.copy_data(str(dest))
    back, sr = sf.read(dest / 'dane' / 'final' / 'pusty.opus')
    assert sr == 24000 and len(back) <= 1 and abs(back).max() < 1e-4


def test_platform_bundles_share_common_files_by_hard_links(fake, monkeypatch):
    monkeypatch.setattr(B, 'copy_python', lambda platform, dest: None)
    monkeypatch.setattr(B, 'copy_data', lambda dest: 0)
    common = str(fake / 'wspolne')
    win = B.build('win', out=str(fake / 'win' / 'Descent-Lektor-PL'), common=common)
    mac = B.build('mac', out=str(fake / 'mac' / 'Descent-Lektor-PL'), common=common)
    assert os.path.samefile(os.path.join(win, 'plugin', 'LektorPL.Core.dll'), os.path.join(mac, 'plugin', 'LektorPL.Core.dll'))
    assert not os.path.samefile(os.path.join(win, 'ustawienia.toml'), os.path.join(mac, 'ustawienia.toml'))   # gracz go zmienia


def test_guide_is_cut_to_platform():
    full = open(B.GUIDE, encoding='utf-8').read()
    win, mac = B.guide_text('win'), B.guide_text('mac')
    assert '<!--' in full and '<!--' not in win + mac
    assert 'instaluj-win.ps1' in win and 'instaluj-mac.sh' not in win and 'Notatnik' in win and 'TextEdit' not in win
    assert 'instaluj-mac.sh' in mac and 'instaluj-win.ps1' not in mac and 'TextEdit' in mac and 'Notatnik' not in mac
    for text in (win, mac):
        assert '| Ctrl + L |' in text and '\n\n\n' not in text
    assert len(win.splitlines()) < 140 and len(mac.splitlines()) < 140
