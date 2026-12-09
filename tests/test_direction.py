"""Tempo i pauzy (D34), przełączniki companiona (D21, D30, D31), klucz cache fragmentu."""
import pytest

from lektor import direction as D


@pytest.mark.parametrize('chars, speed', [(10, 1.2), (80, 1.2), (190, 1.3), (300, 1.4), (1000, 1.4)])
def test_tempo_ramp(chars, speed):
    assert D.tempo('komunikat_questu', chars) == (speed, D.PAUSE)


def test_scene_narration_keeps_natural_tempo():
    assert D.tempo('narracja_fabularna', 500) == (None, D.SCENE_PAUSE)


@pytest.mark.parametrize('category, key, toggle', [
    ('walka_teren', 'ENEMY_ACTIVATION_BANDIT_BASIC', 'aktywacje'),
    ('walka_teren', 'BANDIT_TACTIC_MULTI_SHOT_HINT', 'aktywacje'),
    ('walka_teren', 'DEFAULT_SPAWN_ENEMY', 'walka_teren'),
    ('cel_misji', 'Q1_OBJECTIVE_1', 'cele'),
    ('dialog', 'Q1_SYRUS_DOOR', 'dialogi'),
    ('zdarzenie', 'TRAVEL_57', 'narracja'),
    ('nieznana', 'X', 'ui'),
    ('system_nagroda', 'UI_ENEMYDEFENSIVE_REMINDER', 'walka_teren'),     # D98
    ('system_nagroda', 'TACTIC_PHASE_DESCRIPTION', 'walka_teren'),
    ('system_nagroda', 'REMOVE_ENEMY', 'nagrody'),
])
def test_toggle(category, key, toggle):
    assert D.toggle(category, key) == toggle


def test_fragment_id_is_stable():
    # Zmiana formatu klucza unieważnia wygenerowane audio: ta wartość może się zmienić tylko świadomie.
    assert D.fragment_id('narrator@abcdef12', 'Dzień dobry.', 1.2) == '91af2045a54f5200'
    assert D.fragment_id('syrus', 'Tak.', None) == '0cc8efafd428b18c'


def test_fragment_id_depends_on_every_field():
    base = D.fragment_id('narrator', 'Tekst.', 1.2)
    assert base != D.fragment_id('syrus', 'Tekst.', 1.2)
    assert base != D.fragment_id('narrator', 'Tekst!', 1.2)
    assert base != D.fragment_id('narrator', 'Tekst.', 1.25)
    assert base != D.fragment_id('narrator', 'Tekst.', None)


def test_split_pieces_interjections():
    """E22: „Hrm” jako wspólny kawałek „Hmm.” (pytające „Hmm?”), „Zaraz!” Vaeriksa osobno; inne wydania bez zmian."""
    from lektor.build import split_pieces
    parts = [('text', 'vaerix', '– Hrm.'), ('text', 'vaerix', 'Działaliśmy bardzo… hrm… dogłębnie.'),
             ('text', 'chance', 'Hrm? Co?'), ('text', 'vaerix', 'Zaraz! Drys? Znam go.'), ('slot', 'narrator', {})]
    out, speeds = split_pieces(parts, 'm4')
    assert [p[2] for p in out] == ['Hmm.', 'Działaliśmy bardzo…', 'Hmm.', 'dogłębnie.', 'Hmm?', 'Co?', 'Zaraz!',
                                   'Drys? Znam go.', {}]
    assert speeds == {'Hmm.': D.SPEED_MIN, 'Hmm?': D.SPEED_MIN, 'Zaraz!': 1.0}
    assert split_pieces([('text', 'galaden', 'Zaraz! Idę.')], 'm4')[0] == [('text', 'galaden', 'Zaraz! Idę.')]
    assert split_pieces(parts, 'm3') == (parts, {})
    # przeciągnięte „są…” Vaeriksa w tempie 1,0 po mnożniku głosu (D120)
    out, speeds = split_pieces([('text', 'vaerix', 'Hrm. Mgły dryfują i zmarli są…')], 'm4')
    assert [p[2] for p in out] == ['Hmm.', 'Mgły dryfują i zmarli są…']
    assert D.voice_speed('vaerix', speeds['Mgły dryfują i zmarli są…'], 'm4') == 1.0
    # każda kwestia bez przycinania końcówki jest osobnym kawałkiem z własnym tempem (D120)
    for text in D.NO_TRIM_TEXTS:
        voice = next(v for p, r, v, s in D.SPLIT_RULES if r == text)[0]
        out, speeds = split_pieces([('text', voice, text)], 'm4')
        assert out == [('text', voice, text)] and text in speeds


def test_drop_repeat():
    """E22: wartość luki nie powtarza słów sprzed luki („Zadanie poboczne: Zadanie poboczne: Nieudane.”)."""
    from lektor.build import drop_repeat
    assert drop_repeat('Ostatnie zadanie: Zdobądźcie szkatułę. Zadanie poboczne:', 'Zadanie poboczne: Nieudane.') == 'Nieudane.'
    assert drop_repeat('Zakrwawiony', 'Zakrwawiony bandyta') == 'bandyta'
    assert drop_repeat('Zakrwawiony', 'Berserker') == 'Berserker'
    assert drop_repeat('Fiolka rozbija się u stóp Ne Krul.', 'Ne Krul') == 'Ne Krul'
    assert drop_repeat('Zadanie poboczne:', 'Zadanie poboczne:') == 'Zadanie poboczne:'
    assert drop_repeat('Atakuje', 'i ktoś') == 'i ktoś'
    assert drop_repeat('Zaktualizowano zadanie:', 'Zadanie poboczne: Nieudane.') == 'Zadanie poboczne: Nieudane.'
