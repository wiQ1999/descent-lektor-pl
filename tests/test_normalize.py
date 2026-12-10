"""Normalizacja: znaczniki, ikony i liczby z odmianą. Zdania testowe są własne, nie z gry."""
import pytest

from lektor import normalize as N
from lektor.normalize import cardinal, clean_markup, normalize, ordinal

DMG = '<link=TERM_DAMAGE>X</link>'


@pytest.mark.parametrize('text, expected', [
    ('Zadaj 2 %s.' % DMG, 'Zadaj dwa obrażenia.'),
    ('Zadaj 5 %s.' % DMG, 'Zadaj pięć obrażeń.'),
    ('Zyskujesz 1 %s.' % DMG, 'Zyskujesz jedno obrażenie.'),
    ('Weź 1 kartę.', 'Weź jedną kartę.'),
    ('Otwórz 2 drzwi.', 'Otwórz dwoje drzwi.'),
    ('Przeczytaj akapit na str. 12.', 'Przeczytaj akapit na stronie dwunastej.'),
    ('Postęp (0/5 żołnierzy)', 'Postęp (zero z pięciu żołnierzy)'),      # E22: licznik z rzeczownikiem
    ('Znajdź klucz ({0}/4)', 'Znajdź klucz ({0} z czterech)'),
])
def test_numbers_agree_with_nouns(text, expected):
    assert normalize(text) == expected


def test_markup_removed():
    assert normalize('<b>Uwaga</b>: <color=#fff>idź</color>.') == 'Uwaga: idź.'
    assert '\x01' not in normalize('Masz %s.' % DMG)


def test_icon_kept_as_token_for_agreement():
    assert clean_markup('2 %s' % DMG) == '2 \x01TERM_DAMAGE\x01'


def test_slots_preserved():
    assert normalize('Masz {0} i {1}.') == 'Masz {0} i {1}.'


def test_stage_directions_dropped():
    assert normalize('SZEPCZE CICHO Tak.') == 'Tak.'


def test_line_breaks_become_sentences():
    assert normalize('Pierwsze\nDrugie') == 'Pierwsze. Drugie'
    assert normalize('Pytanie?\nOdpowiedź') == 'Pytanie? Odpowiedź'


def test_pronounce_spells_name_phonetically():
    from lektor.normalize import pronounce
    assert pronounce('Kehli i kehli, KEHLI oraz Kehlik.') == 'Keli i keli, KELI oraz Kelik.'
    assert pronounce('Bez zmian: Akehli.') == 'Bez zmian: Akehli.'
    assert pronounce('Warrick, u Warricka, WARRICK.') == 'Łorik, u Łorika, ŁORIK.'
    assert pronounce('Mógli, mógliby, wymógli.') == 'Mogli, mogliby, wymógli.'      # E22: literówka gry


def test_number_words():
    assert cardinal(21) == 'dwadzieścia jeden'
    assert cardinal(2, 'acc', 'f') == 'dwie'
    assert cardinal(5, 'gen') == 'pięciu'
    assert ordinal(3) == 'trzeci'


ADV, SUCC, ACT = '<link=TERM_ADVANTAGE>\uf5de</link>', '<link=TERM_SUCCESS>\uf5e8</link>', '<link=TERM_ACTIONS>\uf5e4</link>'


@pytest.mark.parametrize('text, expected', [
    ('Za każdy %s zamieniony na %s weź kartę.' % (ADV, SUCC), 'Za każdy potencjał zamieniony na sukces weź kartę.'),
    ('Dodaj 1 i 1 %s.' % ADV, 'Dodaj jeden i jeden potencjał.'),
    ('1 %s: Zaatakuj.' % ACT, 'jedna akcja: Zaatakuj.'),
    ('2 %s: Zaatakuj.' % ACT, 'dwie akcje: Zaatakuj.'),
    ('Możesz wykonać 1 %s z karty.' % ACT, 'Możesz wykonać jedną akcję z karty.'),
    ('Wróg przyjmuje {1} \uf5e5.', 'Wróg przyjmuje {1} obrażenia.'),
])
def test_icons_without_word_get_glossary_name(text, expected):
    """D103: plus (potencjał), akcja i glif ikony bez linku glosariusza."""
    assert normalize(text) == expected


@pytest.mark.parametrize('text, expected', [
    ('Stary róg \uf5e2', 'ulepszony Stary róg'),
    ('Szara peleryna \uf5e2', 'ulepszona Szara peleryna'),
    ('Kamienne lusterko \uf5e2', 'ulepszone Kamienne lusterko'),
    ('Gogle nocy \uf5e2', 'ulepszone Gogle nocy'),
    ('Rękojeść nocy \uf5e2', 'ulepszona Rękojeść nocy'),
    ('Masz: Szara peleryna \uf5e2, Stary róg i Gogle nocy \uf5e2.', 'Masz: ulepszona Szara peleryna, Stary róg i ulepszone Gogle nocy.'),
])
def test_upgrade_icon_becomes_adjective_before_name(text, expected):
    """D103: ikona ulepszenia po nazwie przedmiotu, przymiotnik w rodzaju nazwy."""
    assert normalize(text) == expected


def test_upgrade_after_list_bullet():
    """E22: punktor listy łupu przed nazwą nie zmienia rodzaju przymiotnika."""
    assert N.upgraded('Dodano:\n  - Szara peleryna \uf5e2 (receptura).') == 'Dodano:\n  - ulepszona Szara peleryna (receptura).'


@pytest.mark.parametrize('text, expected', [
    ('Jeśli cel nie wyrzucił <link=TERM_SURGE>X</link>, odrzuć kartę.', 'Jeśli cel nie wyrzucił wzmocnienia, odrzuć kartę.'),
    ('Wróg nie może wydawać <link=TERM_FATIGUE>X</link>.', 'Wróg nie może wydawać punktu zmęczenia.'),
    ('Nie wydawaj <link=TERM_SURGE>X</link>.', 'Nie wydawaj wzmocnienia.'),
])
def test_icon_after_negated_verb_takes_genitive(text, expected):
    """l13: ikona po przeczonym czasowniku w dopełniaczu."""
    assert normalize(text) == expected



def test_tile_letter_first_and_orphan_bracket():
    """D107: kafel „B13” (litera przed numerem) i nawias bez pary po urwanym znaczniku gry."""
    assert normalize('Wrogowie na kafelku B13.') == 'Wrogowie na kafelku be trzynaście.'
    assert normalize('Bohater może [wykonać przemieszczenie</link></style> 5.') == 'Bohater może wykonać przemieszczenie pięć.'
