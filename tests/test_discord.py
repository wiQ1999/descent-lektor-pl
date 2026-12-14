"""Zgłoszenia na Discord (E23, D121): oczyszczanie, wiadomość, wysyłka z kolejką, zgoda w companionie. Bez sieci."""
import email.parser
import email.policy
import io
import json
import os
import tomllib
import urllib.error

import pytest

from lektor.companion import app as A
from lektor.companion import config as C
from lektor.companion import control as K
from lektor.companion import discord as D
from test_companion import close, entity, lib, msg, run   # noqa: F401 (fikstury)

REAL_URL = D.webhook_url            # conftest podmienia webhook_url na czas testów
HOME = r'C:\Users\gracz'
SCRUB = D.Scrubber(home=HOME, user='gracz', host='PC-GRACZA')
URL = 'https://discord.com/api/webhooks/1/abc'


def local_report(**extra):
    frag = {'id': 'f1', 'file': 'final/f1.ogg', 'text': 'Tekst gry, którego nie wysyłamy.', 'pause': 0.2}
    item = {'token': 7, 'src': 'window', 'key': 'Q7_HELLO', 'resolved': 'Q7_HELLO', 'via': 'key', 'voice': 'kehli',
            'category': 'dialog', 'toggle': 'dialogi', 'missing': ['{0}'], 'fragments': [frag]}
    data = {
        'czas': '2026-12-11 14:00:00', 'kategoria': 'mowca', 'opis_kategorii': 'zły mówca', 'opis': 'powinna mówić Kehli',
        'z_historii': False, 'zrzut': 'ekran.png', 'plugin': '1.2.0', 'model': 'omnivoice',
        'kwestia': item, 'gra_teraz': item, 'kolejka': [item], 'historia': [item],
        'ustawienia': {'tempo': 1.0, 'wyciszony': False, 'glosnosc': 1.0, 'toggles': {'dialogi': True}},
        'zdarzenia_pluginu': [
            {'ago_s': 3.0, 'ev': 'open', 'key': 'Q7_HELLO', 'text': 'Tekst okna', 'actor': 'Kehli', 'title': 'Tytuł okna',
             'args': [{'i': 0, 'type': 'RawText', 'as_key': False, 'value': 'Łup z luki'},
                      {'i': 1, 'type': 'LocalizationKey', 'as_key': 'Miecz z tłumaczenia', 'value': 'ITEM_SWORD'},
                      {'i': 2, 'type': 'Int', 'as_key': False, 'value': '3'}],
             'reward': 'Nagroda tekstem', 'items': [{'name': 'Miecz', 'name_key': 'ITEM_SWORD', 'desc': 'Opis', 'desc_key': 'ITEM_SWORD_DESC'}]},
            {'ago_s': 2.0, 'ev': 'scene', 'name': 'Town'},
            {'ago_s': 1.0, 'ev': 'shown', 'ui_text': 'Napis', 'reason': 'x'},
            {'ago_s': 0.5, 'ev': 'report', 'dir': HOME + r'\Descent-Lektor-PL\zgloszenia\20261211-140000',
             'shot': HOME + r'\Descent-Lektor-PL\zgloszenia\20261211-140000\ekran.png'},
        ],
        'dziennik_companiona': [{'ago_s': 0.1, 'ev': 'report_error', 'error': "FileNotFoundError('C:\\Users\\gracz\\x.json')"},
                                {'ev': 'note', 'msg': 'konto gracza na PC-GRACZA'}],
    }
    data.update(extra)
    return data


def folder_with_report(tmp_path, name='20261211-140000', shot=b'\x89PNG fake', **extra):
    f = tmp_path / 'zgloszenia' / name
    f.mkdir(parents=True)
    (f / 'zgloszenie.json').write_text(json.dumps(local_report(**extra), ensure_ascii=False), encoding='utf-8')
    if shot is not None:
        (f / 'ekran.png').write_bytes(shot)
    return f


def all_strings(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from all_strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from all_strings(v)
    elif isinstance(o, str):
        yield o


# ---------- oczyszczanie ----------

def test_scrubber_paths_home_user_host():
    assert SCRUB.text(HOME + r'\Descent-Lektor-PL\zgloszenia\x\ekran.png') == 'ekran.png'
    assert SCRUB.text('/Users/gracz/Descent-Lektor-PL/logs/') == 'logs'
    assert SCRUB.text("błąd 'C:\\Gry\\plik.json' i tyle") == "błąd 'plik.json' i tyle"
    assert SCRUB.text('konto Gracz na pc-gracza') == 'konto <konto> na <komputer>'
    assert SCRUB.text('Q7_HELLO') == 'Q7_HELLO'


def test_outgoing_keeps_keys_drops_game_text_and_paths():
    out = D.outgoing(local_report(), {'plugin': '1.2.0'}, SCRUB)
    strings = list(all_strings(out))
    for bad in ('Tekst gry', 'Tekst okna', 'Tytuł okna', 'Łup z luki', 'Napis', 'Miecz', 'Opis', 'gracz', 'PC-GRACZA', 'Nagroda',
                'final/f1.ogg', 'Users'):
        assert not any(bad in s for s in strings), bad
    assert out['kwestia'] == {'token': 7, 'src': 'window', 'key': 'Q7_HELLO', 'resolved': 'Q7_HELLO', 'via': 'key',
                              'voice': 'kehli', 'category': 'dialog', 'toggle': 'dialogi', 'missing': ['{0}'],
                              'fragments': [{'id': 'f1', 'pause': 0.2}]}
    ev = out['zdarzenia_pluginu'][0]
    assert ev['actor'] == 'Kehli' and 'title' not in ev and 'text' not in ev
    assert ev['args'][0] == {'i': 0, 'type': 'RawText', 'as_key': False, 'value_len': 10}
    assert ev['args'][1] == {'i': 1, 'type': 'LocalizationKey', 'as_key': True, 'value': 'ITEM_SWORD'}
    assert ev['args'][2]['value'] == '3'
    assert ev['items'] == [{'name_key': 'ITEM_SWORD', 'desc_key': 'ITEM_SWORD_DESC'}]
    assert out['zdarzenia_pluginu'][1]['name'] == 'Town'
    assert out['zdarzenia_pluginu'][3]['dir'] == '20261211-140000' and out['zdarzenia_pluginu'][3]['shot'] == 'ekran.png'
    assert out['opis'] == 'powinna mówić Kehli' and out['wersja'] == {'plugin': '1.2.0'} and out['system']


def test_thread_name_and_message():
    rep = D.outgoing(local_report(opis='x' * 300), {}, SCRUB)
    name = D.thread_name(rep)
    assert name.startswith('[mowca] Q7_HELLO · kehli · xxx') and len(name) <= D.THREAD_MAX
    m = D.message(rep, '20261211-140000', True)
    assert m['thread_name'] == name and m['allowed_mentions'] == {'parse': []}
    embed = m['embeds'][0]
    assert embed['image']['url'] == 'attachment://ekran.png' and embed['description'] == 'x' * 300
    assert [f['name'] for f in embed['fields']] == ['Kwestia', 'Głos', 'Wersja', 'Braki']
    rep = D.outgoing(local_report(opis='', kwestia=None), {}, SCRUB)
    m = D.message(rep, 'f', False)
    assert D.thread_name(rep) == '[mowca] bez kwestii · -' and 'image' not in m['embeds'][0]
    assert 'description' not in m['embeds'][0] and 'bez zrzutu' in m['embeds'][0]['footer']['text']


def test_multipart_parts():
    body, ctype = D.multipart({'a': 'ż'}, [('ekran.png', b'PNG', 'image/png'), ('z.json', b'{}', 'application/json')])
    parsed = email.parser.BytesParser(policy=email.policy.default).parsebytes(
        b'Content-Type: ' + ctype.encode() + b'\r\n\r\n' + body)
    parts = list(parsed.iter_parts())
    assert parts[0].get_param('name', header='content-disposition') == 'payload_json'
    assert json.loads(parts[0].get_content()) == {'a': 'ż'}
    assert parts[1].get_filename() == 'ekran.png' and parts[1].get_content() == b'PNG'
    assert parts[2].get_param('name', header='content-disposition') == 'files[1]'


# ---------- wysyłka ----------

class Resp:
    def __init__(self, status, body):
        self.status, self._body = status, body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Opener:
    """Kolejne odpowiedzi: (status, dict) albo wyjątek; zapamiętuje żądania."""

    def __init__(self, *answers):
        self.answers, self.requests = list(answers), []

    def __call__(self, req, timeout=None, context=None):
        self.requests.append(req)
        a = self.answers.pop(0)
        if isinstance(a, Exception):
            raise a
        status, body = a
        if status >= 400:
            raise urllib.error.HTTPError(req.full_url, status, 'x', {'Retry-After': '0.1'}, io.BytesIO(json.dumps(body).encode()))
        return Resp(status, json.dumps(body).encode())


def test_send_success_marks_folder(tmp_path):
    f = folder_with_report(tmp_path)
    D.mark_pending(str(f))
    op = Opener((200, {'id': '55', 'channel_id': '66'}))
    assert D.send(URL, str(f), {'plugin': '1.2.0'}, op, scrub=SCRUB) == 'wyslane'
    req = op.requests[0]
    assert req.full_url == URL + '?wait=true' and req.get_header('User-agent').startswith('LektorPL (')
    assert b'"thread_name"' in req.data and b'filename="ekran.png"' in req.data and b'Tekst gry' not in req.data
    assert json.loads((f / D.SENT).read_text(encoding='utf-8'))['watek'] == '66'
    assert not (f / D.PENDING).exists() and D.pending(str(tmp_path / 'zgloszenia')) == []


def test_send_retries_429_then_succeeds(tmp_path):
    f = folder_with_report(tmp_path, shot=None)
    waits = []
    op = Opener((429, {'retry_after': 0.7}), (200, {'id': '1'}))
    assert D.send(URL, str(f), None, op, waits.append, SCRUB) == 'wyslane'
    assert waits == [0.7] and b'filename="ekran.png"' not in op.requests[1].data


def test_send_network_error_and_server_error_wait_for_later(tmp_path):
    f = folder_with_report(tmp_path)
    D.mark_pending(str(f))
    assert D.send(URL, str(f), None, Opener(urllib.error.URLError('offline')), scrub=SCRUB) == 'pozniej'
    assert D.send(URL, str(f), None, Opener((502, {'message': 'x'})), scrub=SCRUB) == 'pozniej'
    mark = json.loads((f / D.PENDING).read_text(encoding='utf-8'))
    assert mark['proby'] == 2 and mark['blad'].startswith('HTTP 502')
    assert D.pending(str(tmp_path / 'zgloszenia')) == [str(f)]


def test_send_client_error_is_final(tmp_path):
    f = folder_with_report(tmp_path)
    D.mark_pending(str(f))
    assert D.send(URL, str(f), None, Opener((400, {'code': 50035})), scrub=SCRUB) == 'blad'
    assert json.loads((f / D.PENDING).read_text(encoding='utf-8'))['proby'] == D.MAX_ATTEMPTS
    assert D.pending(str(tmp_path / 'zgloszenia')) == []


def test_big_screenshot_is_skipped(tmp_path, monkeypatch):
    monkeypatch.setattr(D, 'MAX_FILE', 4)
    f = folder_with_report(tmp_path, shot=b'12345')
    op = Opener((200, {}))
    assert D.send(URL, str(f), None, op, scrub=SCRUB) == 'wyslane'
    assert b'filename="ekran.png"' not in op.requests[0].data and 'bez zrzutu' in op.requests[0].data.decode('utf-8')


def test_jpeg_copy_goes_instead_of_big_png(tmp_path, monkeypatch):
    monkeypatch.setattr(D, 'MAX_FILE', 4)
    f = folder_with_report(tmp_path, shot=b'12345')            # PNG ponad limit, np. zrzut z 8K
    (f / 'ekran.jpg').write_bytes(b'JPG')
    op = Opener((200, {}))
    assert D.send(URL, str(f), None, op, scrub=SCRUB) == 'wyslane'
    data = op.requests[0].data
    assert b'filename="ekran.jpg"' in data and b'image/jpeg' in data and b'attachment://ekran.jpg' in data
    assert b'filename="ekran.png"' not in data and 'bez zrzutu' not in data.decode('utf-8')


def test_sender_thread_retries_old_reports_and_stops_on_deleted_webhook(tmp_path):
    root = tmp_path / 'zgloszenia'
    old = folder_with_report(tmp_path, '20261210-100000')
    D.mark_pending(str(old))
    folder_with_report(tmp_path, '20261210-110000')            # bez znacznika: bez zgody, zostaje lokalnie
    new = folder_with_report(tmp_path, '20261211-120000')
    op = Opener((200, {'id': '1'}), (404, {'message': 'Unknown Webhook'}))
    s = D.Sender(URL, str(root), lambda: True, opener=op, sleep=lambda s: None)
    s.start()
    assert s.results.get(timeout=5) == (str(old), 'wyslane', False)
    D.mark_pending(str(new))
    s.submit(str(new))
    assert s.results.get(timeout=5) == (str(new), 'blad', True)
    assert s.disabled and len(op.requests) == 2
    s.stop()


def test_sender_waits_without_consent(tmp_path):
    f = folder_with_report(tmp_path)
    D.mark_pending(str(f))
    op = Opener()
    s = D.Sender(URL, str(tmp_path / 'zgloszenia'), lambda: False, opener=op)
    s.start()
    assert s.jobs.empty() and op.requests == []
    s.submit(str(f))
    assert s.results.get(timeout=5) == (str(f), 'pozniej', True) and op.requests == []
    s.stop()


# ---------- adres, wersja, ustawienia ----------

def test_webhook_url_sources(tmp_path, monkeypatch):
    monkeypatch.setenv(D.ENV, URL)
    assert REAL_URL() == URL
    monkeypatch.setenv(D.ENV, 'https://example.com/hook')
    assert REAL_URL() is None
    dev = tmp_path / '.env.discord.local'
    dev.write_text('# komentarz\nDISCORD_WEBHOOK_URL=%s\n' % URL, encoding='utf-8')
    assert D.dev_url(str(dev)) == URL and D.dev_url(str(tmp_path / 'brak')) == ''


def test_package_version(tmp_path):
    (tmp_path / 'wersja.txt').write_text('Lektor PL\nsystem: Windows\nplugin: 1.2.0\nzakres: cała gra\nzbudowano: 2026-12-11, commit abc\n',
                                         encoding='utf-8')
    assert D.package_version(str(tmp_path)) == {'plugin': '1.2.0', 'zakres': 'cała gra', 'zbudowano': '2026-12-11, commit abc'}
    assert D.package_version(None) == {}


def test_config_default_has_no_consent(tmp_path):
    assert C.load(str(tmp_path / 'c.toml'))['zgloszenia'] == {'zgoda': False}


class FakeSender:
    def __init__(self):
        self.submitted = []
        import queue
        self.results = queue.Queue()

    def submit(self, folder):
        self.submitted.append(folder)


def test_remote_consent_and_report_flow(run, tmp_path):
    f = tmp_path / 'ustawienia.toml'
    f.write_text('volume = 1.0\n', encoding='utf-8')
    log = A.Log(str(tmp_path / 'logs' / 'c.jsonl'))
    d = run.d
    sender = FakeSender()
    r = A.Remote({'file': str(f), 'skroty': K.KEYS, 'zgloszenia': {'zgoda': False}}, d, A.Link(), log,
                 str(tmp_path / 'logs'), sender=sender)
    assert r.message(run.clock())['report_online'] is True and r.message(run.clock())['report_consent'] is False
    d.handle(msg(1, 'HELLO'))
    r.handle({'ev': 'report', 'category': 'cisza', 'opis': 'nic', 'wyslij': True, 'dir': str(tmp_path / 'zgloszenia' / 'a')},
             run.clock())
    assert sender.submitted == [] and not (tmp_path / 'zgloszenia' / 'a' / D.PENDING).exists()
    assert 'na tym komputerze' in d.state()['notice']['text']
    v = d.version
    assert r.handle({'ev': 'control', 'cmd': 'zgoda', 'value': True}, run.clock())
    assert d.version > v and tomllib.loads(f.read_text(encoding='utf-8'))['zgloszenia'] == {'zgoda': True}
    assert r.message(run.clock())['report_consent'] is True
    b = tmp_path / 'zgloszenia' / 'b'
    r.handle({'ev': 'report', 'category': 'cisza', 'opis': ' brak lektora ', 'wyslij': True, 'dir': str(b)}, run.clock())
    assert sender.submitted == [str(b)] and (b / D.PENDING).exists()
    assert json.loads((b / 'zgloszenie.json').read_text(encoding='utf-8'))['opis'] == 'brak lektora'
    sender.results.put((str(b), 'wyslane', True))
    r.pump(run.clock())
    assert d.state()['notice']['text'] == A.SEND_NOTICES['wyslane']
    r.handle({'ev': 'report', 'category': 'inne', 'wyslij': False, 'dir': str(tmp_path / 'zgloszenia' / 'c')}, run.clock())
    assert sender.submitted == [str(b)]
    log.close()


def test_remote_without_webhook_is_local(run, tmp_path):
    log = A.Log(str(tmp_path / 'logs' / 'c.jsonl'))
    r = A.Remote({'file': str(tmp_path / 'u.toml'), 'zgloszenia': {'zgoda': True}}, run.d, A.Link(), log, str(tmp_path / 'logs'))
    assert r.message(run.clock())['report_online'] is False
    run.d.handle(msg(1, 'HELLO'))
    r.handle({'ev': 'report', 'category': 'cisza', 'wyslij': True, 'dir': str(tmp_path / 'z' / 'a')}, run.clock())
    assert not os.path.exists(tmp_path / 'z' / 'a' / D.PENDING)
    log.close()


def test_bundle_writes_webhook_and_settings_ask_for_consent(tmp_path, monkeypatch):
    from lektor import bundle as B
    (tmp_path / 'lektor' / 'companion').mkdir(parents=True)
    monkeypatch.setenv(D.ENV, URL)
    assert B.write_webhook(str(tmp_path))
    assert (tmp_path / 'lektor' / 'companion' / D.FILE).read_text(encoding='utf-8') == URL + '\n'
    monkeypatch.setenv(D.ENV, 'zly-adres')
    monkeypatch.setattr(D, 'dev_url', lambda f: '')
    assert not B.write_webhook(str(tmp_path / 'inny'))
    cfg = tomllib.loads(B.settings_text(False))
    assert cfg['zgloszenia'] == {'zgoda': False}
