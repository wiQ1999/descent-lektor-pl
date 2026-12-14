"""Wysyłka zgłoszeń z gry na kanał forum Discorda (E23, D121).

Zgłoszenie zostaje w zgloszenia/<data-godzina>/ (zgloszenie.json i ekran.jpg, w starszych ekran.png). Gdy gracz zgodził się na wysyłkę
(`[zgloszenia] zgoda` w ustawienia.toml), companion zakłada wątek na kanale forum przez webhook:

  - nazwa wątku: kategoria, klucz kwestii, głos i początek opisu gracza;
  - embed z kategorią, opisem, kwestią i wersją oraz zrzutem ekranu;
  - załącznik zgloszenie.json z białej listy pól: klucze, głosy, id fragmentów, ustawienia lektora, zdarzenia z 60 s
    bez tekstów gry. Ścieżki skracamy do nazwy pliku, katalog domowy, nazwę konta i komputera zamieniamy na znaczniki.

Wysyłka idzie w osobnym wątku, żeby nie wstrzymywać odtwarzania. Folder z niewysłanym zgłoszeniem ma znacznik
do_wyslania.json (liczba prób, ostatni błąd), a po wysyłce wyslane.json; niewysłane wychodzą przy następnym starcie
companiona albo po kolejnej udanej wysyłce. Adres webhooka: zmienna LEKTOR_DISCORD_WEBHOOK, plik webhook.txt obok
modułu (paczka, `lektor bundle`) albo .env.discord.local w repo (tryb deweloperski).
"""
import getpass
import json
import os
import platform
import queue
import re
import ssl
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid

from .. import paths

ENV = 'LEKTOR_DISCORD_WEBHOOK'
FILE = 'webhook.txt'
DEV_FILE = '.env.discord.local'
PREFIXES = ('https://discord.com/api/webhooks/', 'https://discordapp.com/api/webhooks/')
REPO = 'https://github.com/wiQ1999/descent-lektor-pl'
SENT, PENDING = 'wyslane.json', 'do_wyslania.json'
MAX_ATTEMPTS = 5
SHOTS = (('ekran.jpg', 'image/jpeg'), ('ekran.png', 'image/png'))   # zrzut z pluginu od E23, starsze zgłoszenia
MAX_FILE = 19 * 1024 * 1024         # Discord: 20 MiB na plik (test 2026-12-11: 19 MiB przechodzi, 21 MiB to 413)
OPIS_MAX = 300
THREAD_MAX = 100
TIMEOUT_S = 60
RETRY_429 = 3

TEXT_FIELDS = {'text', 'ui_text', 'desc', 'text_norm', 'body'}     # teksty gry w zdarzeniach pluginu i companiona
NAME_FIELDS = {'name', 'title', 'reward'}                          # zostają tylko jako klucz (poza nazwą sceny)
KEYLIKE = re.compile(r'^[A-Za-z0-9_#.:-]{1,120}$')
NUMBER = re.compile(r'^-?\d+([.,]\d+)?$')
ABSPATH = re.compile(r'^(?:[A-Za-z]:[\\/]|\\\\|/)')
INLINE_PATH = re.compile(r'(?:[A-Za-z]:[\\/]|\\\\)[^\'"\n]*')
SYSTEMS = {'win32': 'Windows', 'darwin': 'macOS'}


# ---------- adres i tożsamość klienta ----------

def webhook_url():
    """Adres webhooka albo None (wysyłka wyłączona)."""
    url = os.environ.get(ENV, '').strip()
    if not url:
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), FILE)
        if os.path.exists(f):
            with open(f, encoding='utf-8-sig') as fh:
                url = fh.read().strip()
    if not url and os.path.isdir(os.path.join(paths.ROOT, '.git')):
        url = dev_url(os.path.join(paths.ROOT, DEV_FILE))
    return url if url.startswith(PREFIXES) else None


def dev_url(file):
    if not os.path.exists(file):
        return ''
    with open(file, encoding='utf-8-sig') as fh:
        for line in fh:
            if line.strip().startswith('DISCORD_WEBHOOK_URL='):
                return line.split('=', 1)[1].strip()
    return ''


def ssl_context():
    """TLS z pakietem certyfikatów certifi: ten sam tor na Windows i Macu (Python z paczki nie czyta pęku kluczy macOS)."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def system_name():
    return '%s %s' % (SYSTEMS.get(sys.platform, sys.platform), platform.mac_ver()[0] if sys.platform == 'darwin'
                      else platform.release())


def package_version(folder):
    """Pola z wersja.txt paczki (plugin, zakres, zbudowano) albo pusty słownik (tryb deweloperski)."""
    out = {}
    f = os.path.join(folder, 'wersja.txt') if folder else None
    if f and os.path.exists(f):
        with open(f, encoding='utf-8') as fh:
            for line in fh:
                k, sep, v = line.partition(':')
                if sep and k.strip() in ('plugin', 'zakres', 'zbudowano'):
                    out[k.strip()] = v.strip()
    return out


# ---------- oczyszczanie ----------

class Scrubber:
    """Usuwa z tekstów katalog domowy, nazwę konta i komputera; ścieżki bezwzględne skraca do nazwy pliku."""

    def __init__(self, home=None, user=None, host=None):
        home = home if home is not None else os.path.expanduser('~')
        self.homes = sorted({h for h in (home, home.replace('\\', '/'), home.replace('/', '\\')) if len(h) > 3},
                            key=len, reverse=True)
        try:
            user = user if user is not None else getpass.getuser()
        except Exception:                       # brak zmiennych konta: zostaje sam katalog domowy
            user = ''
        host = host if host is not None else platform.node()
        self.words = sorted(((w, tag) for w, tag in ((user, '<konto>'), (host, '<komputer>')) if w and len(w) >= 3),
                            key=lambda wt: len(wt[0]), reverse=True)     # dłuższe najpierw: nazwa komputera bywa z kontem

    def text(self, s):
        if ABSPATH.match(s) and '\n' not in s:
            return re.split(r'[\\/]', s.rstrip('\\/'))[-1]
        for h in self.homes:
            s = s.replace(h, '~')
        s = INLINE_PATH.sub(lambda m: re.split(r'[\\/]', m.group(0).rstrip('\\/'))[-1], s)
        for w, tag in self.words:
            s = re.sub(re.escape(w), tag, s, flags=re.IGNORECASE)
        return s


def is_key(v):
    return isinstance(v, str) and bool(KEYLIKE.match(v)) and (v.upper() == v or '_' in v)


def clean(v, scrub, ev=None):
    """Zdarzenie bez tekstów gry: bez pól tekstu, nazwy tylko jako klucze, argumenty tekstowe jako długość."""
    if isinstance(v, dict):
        ev = v.get('ev', ev)
        out = {}
        for k, x in v.items():
            if k in TEXT_FIELDS:
                continue
            if k in NAME_FIELDS and not (ev == 'scene' or x is None or is_key(x)):
                continue
            if 'as_key' in v and k == 'as_key':         # argument okna: as_key to tekst klucza z tłumaczenia gry
                out[k] = bool(x)
                continue
            if 'as_key' in v and k == 'value' and isinstance(x, str) and not (is_key(x) or NUMBER.match(x)):
                out['value_len'] = len(x)
                continue
            out[k] = clean(x, scrub, ev)
        return out
    if isinstance(v, list):
        return [clean(x, scrub, ev) for x in v]
    if isinstance(v, str):
        return scrub.text(v)
    return v


def item(it):
    """Kwestia: klucze, głos i id fragmentów (bez tekstu i plików)."""
    if not it:
        return None
    out = {k: it.get(k) for k in ('token', 'src', 'key', 'resolved', 'via', 'voice', 'category', 'toggle', 'missing')}
    out['fragments'] = [{'id': f.get('id'), 'pause': f.get('pause')} for f in it.get('fragments') or []]
    return out


def outgoing(data, version, scrub):
    """Zgłoszenie do wysłania z lokalnego zgloszenie.json (biała lista pól)."""
    opis = (data.get('opis') or '').strip()[:OPIS_MAX]
    return {
        'czas': data.get('czas'),
        'kategoria': data.get('kategoria'),
        'opis_kategorii': data.get('opis_kategorii'),
        'opis': scrub.text(opis) if opis else '',
        'z_historii': data.get('z_historii'),
        'plugin': data.get('plugin'),
        'model': data.get('model'),
        'wersja': version,
        'system': system_name(),
        'kwestia': item(data.get('kwestia')),
        'gra_teraz': item(data.get('gra_teraz')),
        'kolejka': [item(x) for x in data.get('kolejka') or []],
        'historia': [item(x) for x in data.get('historia') or []],
        'ustawienia': data.get('ustawienia'),
        'zdarzenia_pluginu': clean(data.get('zdarzenia_pluginu') or [], scrub),
        'dziennik_companiona': clean(data.get('dziennik_companiona') or [], scrub),
    }


# ---------- wiadomość ----------

def thread_name(rep):
    k = rep.get('kwestia') or {}
    parts = ['[%s] %s' % (rep.get('kategoria') or 'inne', k.get('resolved') or k.get('key') or 'bez kwestii'),
             k.get('voice') or '-']
    if rep.get('opis'):
        parts.append(' '.join(rep['opis'].split())[:40])
    name = ' · '.join(parts)
    return name if len(name) <= THREAD_MAX else name[:THREAD_MAX - 1] + '…'


def message(rep, folder, shot):
    k = rep.get('kwestia') or {}
    v = rep.get('wersja') or {}
    fields = [
        {'name': 'Kwestia', 'value': '`%s`' % (k.get('resolved') or k.get('key')) if k else 'brak', 'inline': True},
        {'name': 'Głos', 'value': k.get('voice') or '-', 'inline': True},
        {'name': 'Wersja', 'value': 'plugin %s · %s' % (rep.get('plugin') or v.get('plugin') or '?', rep['system']),
         'inline': True},
    ]
    if k.get('missing'):
        fields.append({'name': 'Braki', 'value': ', '.join(k['missing'])[:1000], 'inline': False})
    embed = {
        'title': ('Zgłoszenie: %s' % (rep.get('opis_kategorii') or rep.get('kategoria') or 'inne'))[:250],
        'color': 0xDBB361,
        'fields': fields,
        'footer': {'text': 'Lektor PL · %s%s%s' % (folder, ' · kwestia z historii' if rep.get('z_historii') else '',
                                                  '' if shot else ' · bez zrzutu ekranu')},
    }
    if rep.get('opis'):
        embed['description'] = rep['opis']
    if shot:
        embed['image'] = {'url': 'attachment://' + (shot[0] if isinstance(shot, tuple) else 'ekran.png')}
    return {'username': 'Lektor PL', 'thread_name': thread_name(rep), 'embeds': [embed],
            'allowed_mentions': {'parse': []}}


def multipart(payload, files):
    b = uuid.uuid4().hex
    parts = [('--%s\r\nContent-Disposition: form-data; name="payload_json"\r\nContent-Type: application/json\r\n\r\n'
              % b).encode() + json.dumps(payload, ensure_ascii=False).encode('utf-8') + b'\r\n']
    for i, (name, data, ctype) in enumerate(files):
        parts.append(('--%s\r\nContent-Disposition: form-data; name="files[%d]"; filename="%s"\r\nContent-Type: %s\r\n\r\n'
                      % (b, i, name, ctype)).encode() + data + b'\r\n')
    parts.append(('--%s--\r\n' % b).encode())
    return b''.join(parts), 'multipart/form-data; boundary=%s' % b


# ---------- wysyłka ----------

def read_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def write_json(path, data):
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def mark_pending(folder):
    """Znacznik zgłoszenia do wysłania (przed pierwszą próbą: przetrwa zamknięcie gry)."""
    path = os.path.join(folder, PENDING)
    if not os.path.exists(path) and not os.path.exists(os.path.join(folder, SENT)):
        write_json(path, {'proby': 0})


def pending(root):
    """Foldery zgłoszeń czekające na wysyłkę (najstarsze pierwsze)."""
    if not root or not os.path.isdir(root):
        return []
    out = []
    for name in sorted(os.listdir(root)):
        folder = os.path.join(root, name)
        mark = read_json(os.path.join(folder, PENDING))
        if mark is not None and not os.path.exists(os.path.join(folder, SENT)) and mark.get('proby', 0) < MAX_ATTEMPTS:
            out.append(folder)
    return out


def post(url, body, ctype, version, opener, sleep):
    """POST z obsługą 429; zwraca (status, treść odpowiedzi jako dict albo tekst)."""
    req = urllib.request.Request(url + ('&' if '?' in url else '?') + 'wait=true', data=body, method='POST', headers={
        'Content-Type': ctype, 'User-Agent': 'LektorPL (%s, %s)' % (REPO, version or 'dev')})
    for attempt in range(RETRY_429 + 1):
        try:
            with opener(req, timeout=TIMEOUT_S, context=ssl_context()) as r:
                return r.status, json.loads(r.read() or b'{}')
        except urllib.error.HTTPError as e:
            raw = e.read()
            try:
                info = json.loads(raw)
            except ValueError:
                info = raw[:300].decode('utf-8', 'replace')
            if e.code == 429 and attempt < RETRY_429:
                wait = info.get('retry_after') if isinstance(info, dict) else None
                wait = float(wait or e.headers.get('Retry-After') or e.headers.get('X-RateLimit-Reset-After') or 1.0)
                sleep(min(30.0, max(0.5, wait)))
                continue
            return e.code, info
    return 429, 'limit'


def screenshot(folder):
    """Zrzut do wysyłki: kopia JPEG z pluginu (do 1920 px), a bez niej PNG, jeśli mieści się w limicie Discorda."""
    for name, ctype in SHOTS:
        path = os.path.join(folder, name)
        if os.path.exists(path) and 0 < os.path.getsize(path) <= MAX_FILE:
            return name, ctype
    return None


def send(url, folder, version=None, opener=urllib.request.urlopen, sleep=time.sleep, scrub=None):
    """Jedna próba wysyłki zgłoszenia z folderu. Zwraca 'wyslane', 'pozniej' (sieć, serwer) albo 'blad' (trwały)."""
    data = read_json(os.path.join(folder, 'zgloszenie.json'))
    if data is None:
        return finish(folder, 'blad', 'brak zgloszenie.json')
    rep = outgoing(data, version or {}, scrub or Scrubber())
    shot = screenshot(folder)
    files = []
    if shot:
        with open(os.path.join(folder, shot[0]), 'rb') as fh:
            files.append((shot[0], fh.read(), shot[1]))
    files.append(('zgloszenie.json', json.dumps(rep, ensure_ascii=False, indent=1).encode('utf-8'), 'application/json'))
    body, ctype = multipart(message(rep, os.path.basename(folder), shot), files)
    try:
        status, info = post(url, body, ctype, rep.get('plugin'), opener, sleep)
    except (urllib.error.URLError, OSError, ValueError) as e:
        return finish(folder, 'pozniej', repr(getattr(e, 'reason', e))[:200])
    if 200 <= status < 300:
        info = info if isinstance(info, dict) else {}
        write_json(os.path.join(folder, SENT), {'czas': time.strftime('%Y-%m-%d %H:%M:%S'), 'wiadomosc': info.get('id'),
                                                'watek': info.get('channel_id')})
        try:
            os.remove(os.path.join(folder, PENDING))
        except OSError:
            pass
        return 'wyslane'
    detail = 'HTTP %d %s' % (status, json.dumps(info, ensure_ascii=False)[:200] if isinstance(info, dict) else info)
    return finish(folder, 'pozniej' if status == 429 or status >= 500 else 'blad', detail)


def finish(folder, outcome, error):
    path = os.path.join(folder, PENDING)
    mark = read_json(path, {'proby': 0})
    mark['proby'] = MAX_ATTEMPTS if outcome == 'blad' else mark.get('proby', 0) + 1
    mark['blad'] = error
    mark['czas'] = time.strftime('%Y-%m-%d %H:%M:%S')
    try:
        write_json(path, mark)
    except OSError:
        pass
    return outcome


class Sender:
    """Wątek wysyłki: kolejka folderów, wyniki dla pętli companiona (`results`)."""

    def __init__(self, url, root, allowed, version=None, log=None, opener=urllib.request.urlopen, sleep=time.sleep):
        self.url, self.root, self.allowed, self.version = url, root, allowed, version or {}
        self.log = log or (lambda rec: None)
        self.opener, self.sleep = opener, sleep
        self.jobs = queue.Queue()
        self.results = queue.Queue()
        self.disabled = False
        self._queued = set()
        self._lock = threading.Lock()
        self._thread = None

    def start(self, retry=True):
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        if retry:
            self.retry()

    def submit(self, folder, announce=True):
        with self._lock:
            if folder in self._queued:
                return
            self._queued.add(folder)
        self.jobs.put((folder, announce))

    def retry(self):
        """Niewysłane zgłoszenia z wcześniejszych sesji (bez komunikatów w grze)."""
        if self.allowed() and not self.disabled:
            for folder in pending(self.root):
                self.submit(folder, announce=False)

    def _loop(self):
        while True:
            folder, announce = self.jobs.get()
            if folder is None:
                return
            try:
                if self.disabled or not self.allowed():
                    outcome = 'pozniej'
                else:
                    outcome = send(self.url, folder, self.version, self.opener, self.sleep)
            except Exception as e:                  # wysyłka nie może zatrzymać companiona
                outcome = finish(folder, 'pozniej', repr(e)[:200])
            mark = read_json(os.path.join(folder, PENDING)) or {}
            self.log({'ev': 'report_send', 'dir': os.path.basename(folder), 'outcome': outcome,
                      'attempts': mark.get('proby'), 'error': mark.get('blad')})
            if outcome == 'blad' and str(mark.get('blad', '')).startswith(('HTTP 401', 'HTTP 403', 'HTTP 404')):
                self.disabled = True                # webhook usunięty albo zły adres: koniec prób w tej sesji
            with self._lock:
                self._queued.discard(folder)
            self.results.put((folder, outcome, announce))
            if outcome == 'wyslane':
                self.retry()

    def stop(self):
        self.jobs.put((None, False))
