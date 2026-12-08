import json
"""Podział okien narratora na głosy postaci i jedno tempo narratora (E16, D101). Zdania testowe własne."""
from lektor import build as B
from lektor import direction as D
from lektor import speakers as S


def kinds(text):
    return [(k, t) for k, t, _ in S.split(text)]


def test_dialogue_with_attribution_after():
    assert kinds('– Ruszamy o świcie – mówi Brynn. – Nie ma na co czekać.') == [
        ('s', 'Ruszamy o świcie'), ('n', 'mówi Brynn.'), ('s', 'Nie ma na co czekać.')]


def test_dash_inside_narration_is_not_speech():
    assert kinds('Strażnik – sądząc po zbroi – służy tu od lat.') == [('n', 'Strażnik – sądząc po zbroi – służy tu od lat.')]


def test_speech_after_sentence_end():
    assert kinds('Kowal odkłada młot. – Gotowe, panie.') == [('n', 'Kowal odkłada młot.'), ('s', 'Gotowe, panie.')]


def test_speech_without_opening_dash_before_attribution():
    """D102: akapit zaczyna się od mowy, półpauza dopiero przed wtrąceniem z czasownikiem mówienia."""
    assert kinds('Uwaga! Ktoś idzie – mówi cicho Brynn.') == [('s', 'Uwaga! Ktoś idzie'), ('n', 'mówi cicho Brynn.')]
    assert kinds('Droga skręca – wąska i błotnista – w las.') == [('n', 'Droga skręca – wąska i błotnista – w las.')]


def test_letter_in_quotes_read_by_author_before_and_over_paragraphs():
    text = 'Na stole leży list od Adelynn.\n\n„Wracajcie szybko! Czekamy na was.\n\nDo zobaczenia w zamku”.\n\nChowasz list.'
    pieces = S.split(text)
    assert [k for k, _, _ in pieces] == ['n', 'q', 'q', 'n']
    assert S.parts('K', text, {}) == [('narrator', 'Na stole leży list od Adelynn.'),
                                      ('adelynn', 'Wracajcie szybko! Czekamy na was. Do zobaczenia w zamku.'),
                                      ('narrator', 'Chowasz list.')]


def test_short_or_authorless_quotes_stay_narration():
    assert S.parts('K', 'Na tabliczce widnieje napis: „Nie wchodzić”.', {}) is None
    assert S.parts('K', 'Ktoś wyrył na ścianie: „Uciekajcie stąd, póki możecie!”.', {}) is None
    assert [k for k, _, _ in S.split('– Mówili: „Pomóż nam, proszę, szybko!” – opowiada Kehli.')] == ['s', 'n']


def test_guess_name_after_and_continuation():
    pieces = S.split('– Idziemy – mówi Syrus – a potem odpoczniemy.')
    assert [v for v, _ in S.guess('X', pieces)] == ['syrus', 'syrus']


def test_guess_slot_after_is_hero_from_argument():
    pieces = S.split('– Uważaj – szepcze {0}.')
    assert S.guess('X', pieces, ['VariableString'])[0] == ('arg:0', 'luka po')
    assert S.guess('X', pieces, ['EntityName'])[0] == ('enemy:0', 'luka po')


def test_parts_merge_and_punctuation():
    text = '– Ruszamy o świcie, – mówi Brynn. – Nie ma na co czekać.'
    assert S.parts('K', text, {'K': ['brynn', 'brynn']}) == [
        ('brynn', 'Ruszamy o świcie.'), ('narrator', 'Mówi Brynn.'), ('brynn', 'Nie ma na co czekać.')]


def test_parts_override_narrator_and_per_piece():
    text = '– Raz – mówi ktoś. – Dwa.'
    assert S.parts('K', text, {'K': 'narrator'}) is None
    assert S.parts('K', text, {'K': {'pieces': ['nv_gap', 'narrator', 'nv_gap']}}) == [
        ('nv_gap', 'Raz.'), ('narrator', 'Mówi ktoś.'), ('nv_gap', 'Dwa.')]


def test_parts_without_speech_is_none():
    assert S.parts('K', 'Droga prowadzi przez las.', {}) is None


def test_overrides_file_has_only_known_voice_forms():
    for key, v in S.load_overrides().items():
        voices = v['pieces'] if isinstance(v, dict) else [v] if isinstance(v, str) else v
        assert all(x == 'narrator' or x.startswith(('arg:', 'nv_')) or x.isalpha() for x in voices), key


def test_split_voices_makes_hero_versions(monkeypatch):
    monkeypatch.setattr(B.speakers, 'load_overrides', lambda **_: {'K': ['arg:0']})
    r = {'key': 'K', 'tts': 1, 'voice': 'narrator', 'category': 'zdarzenie', 'group': 'travel_act1',
         'text_raw': '– Uważaj – szepcze {0}.', 'args': [{'type': 'VariableString'}], 'hero_variant': []}
    out = B.split_voices([r], 't1')
    assert r['hero_variant'] == ['ARG:0'] and r['split'][0] == ('narrator', 'Uważaj.')
    brynn = next(x for x in out if x['key'] == 'K#brynn')
    assert brynn['split'][0] == ('brynn', 'Uważaj.') and brynn['split'][1][0] == 'narrator'
    assert len(out) == 1 + len(B.scope.HEROES)


def test_split_voices_only_in_test_release_and_groups(monkeypatch):
    monkeypatch.setattr(B.speakers, 'load_overrides', lambda **_: {})
    r = {'key': 'K', 'tts': 1, 'voice': 'narrator', 'category': 'zdarzenie', 'group': 'travel_act2',
         'text_raw': '– Idziemy – mówi Syrus.', 'args': [], 'hero_variant': []}
    assert 'split' not in B.split_voices([dict(r)], 't1')[0]
    assert B.split_voices([dict(r, group='travel_act1')], 'm3')[0].get('split') is None
    assert B.split_voices([dict(r, group='travel_act1')], 't1')[0]['split'][0] == ('syrus', 'Idziemy.')
    # m4 (D107): reguły t1 w całej grze
    assert B.split_voices([dict(r)], 'm4')[0]['split'][0] == ('syrus', 'Idziemy.')


def test_prod_overrides_cover_t1_and_use_known_voice_forms():
    """D107: plik produkcyjny zawiera wszystkie wybory t1 (poza nazwą głosu z Ynfernaelu) i tylko głosy w formie
    nazwy, arg:N albo nv_*."""
    t1 = S.load_overrides()
    prod = S.load_overrides(release='m4')
    assert set(t1) <= set(prod)
    for key, v in prod.items():
        voices = (v.get('pieces') or v['units']) if isinstance(v, dict) else [v] if isinstance(v, str) else v
        assert all(x == 'narrator' or x.startswith(('arg:', 'nv_')) or x.isalpha() for x in voices), key
        assert 'nv_ynfernael' not in voices, key


def test_units_split_sentences_and_dashes():
    """E22: zdanie narracji tuż po wypowiedzi bez półpauzy (tekst gry) dostaje własny kawałek."""
    text = 'zrobię to, ale… Ola wchodzi mu w słowo. – Nie teraz. Później!'
    assert S.units(text) == ['zrobię to, ale…', 'Ola wchodzi mu w słowo.', 'Nie teraz.', 'Później!']
    assert S.units('Czekaj… może jutro.') == ['Czekaj… może jutro.']
    assert S.parts('K', text, {'K': {'units': ['brynn', 'narrator', 'syrus', 'syrus']}}) == [
        ('brynn', 'zrobię to, ale…'), ('narrator', 'Ola wchodzi mu w słowo.'), ('syrus', 'Nie teraz. Później!')]


def test_value_with_speech_becomes_line(monkeypatch):
    """E22 (D120): wartość luki z mową dzielona na głosy jako osobna kwestia; luka czyta wtedy audio tej kwestii."""
    monkeypatch.setattr(B.speakers, 'load_overrides', lambda **_: {'V2': ['nv_gap']})
    monkeypatch.setattr(B.scope, 'slot_keys', lambda *a: ['V1', 'V2', 'V3'])
    terms = {'V1': {'text': 'Syrus kiwa głową. – Idziemy – mówi Syrus.'},
             'V2': {'text': 'Ktoś macha do was. – Dzień dobry!'},
             'V3': {'text': 'Droga prowadzi przez las.'}}
    r = {'key': 'K', 'tts': 1, 'voice': 'narrator', 'category': 'zdarzenie', 'group': 'travel_act1',
         'text_raw': 'Spotkanie. {0}', 'args': [{'type': 'LocalizationKey', 'ref': 'V1'}], 'hero_variant': []}
    out = B.split_voices(B.value_lines([r], terms, {}, 'm4'), 'm4')
    assert {x['key']: [v for v, _ in x['split']] for x in out} == {
        'V1': ['narrator', 'syrus', 'narrator'], 'V2': ['narrator', 'nv_gap']}
    assert B.value_lines([r], terms, {}, 'm3') == []


def test_values_overrides_use_known_voice_forms():
    values = json.load(open(S.VALUE_OVERRIDES['m4'], encoding='utf-8'))
    prod = json.load(open(S.RELEASE_OVERRIDES['m4'], encoding='utf-8'))
    assert not (set(values) - {'_opis'}) & set(prod)
    for key, v in values.items():
        if key.startswith('_'):
            continue
        voices = v.get('pieces') or v.get('units') if isinstance(v, dict) else v
        assert all(x == 'narrator' or x.startswith('nv_') or x.isalpha() for x in voices), key


def test_t1_rules_scope():
    from lektor import scope
    assert scope.t1_rules('t1', 'story_q1') and not scope.t1_rules('t1', 'a2_q11')
    assert scope.t1_rules('m4', 'a2_q11') and scope.t1_rules('m4')
    assert not scope.t1_rules('m3', 'story_q1')


def test_character_line_with_narrator_aside_is_split(monkeypatch):
    """l15: kwestia postaci z wtrąceniem „– mamrocze X, …” i poleceniem po pustym wierszu: oba czyta narrator."""
    monkeypatch.setattr(B.speakers, 'load_overrides', lambda **_: {})
    r = {'key': 'K', 'tts': 1, 'voice': 'kehli', 'category': 'dialog', 'group': 'city', 'args': [], 'hero_variant': [],
         'text_raw': '<i>– Za ciężki młot. – mamrocze Kehli, szkicując. – Coś wymyślę.</i>\n\nStwórz przedmiot.'}
    split = B.split_voices([r], 't1')[0]['split']
    assert [v for v, _ in split] == ['kehli', 'narrator', 'kehli', 'narrator']
    plain = dict({k: v for k, v in r.items() if k != 'split'}, text_raw='– Za ciężki młot. Coś wymyślę.')
    assert 'split' not in B.split_voices([plain], 't1')[0]      # zwykła kwestia postaci bez zmian


def test_narrator_one_tempo_in_test_release():
    r = {'speed': 1.23, 'group': 'town', 'category': 'zdarzenie'}
    assert B.piece_speed(r, 'narrator', 'x' * 40, 't1') == D.SPEED_MAX
    assert B.piece_speed(r, 'narrator', 'x' * 40, 'm3') == 1.23
    assert B.piece_speed(dict(r, group='travel_act2'), 'narrator', 'x', 't1') == 1.23    # poza zakresem testu bez zmian
    assert B.piece_speed(dict(r, speed=None), 'narrator', 'x', 't1') is None              # narracja scen: tempo naturalne
    assert B.piece_speed(r, 'brynn', 'x' * 40, 't1') == 1.23                               # postać: rampa D34
    assert B.piece_speed(dict(r, split=[('brynn', 'x')]), 'brynn', 'x' * 40, 't1') == D.tempo('zdarzenie', 40)[0]


def test_e21_scene_tempo_and_vaerix_factor_only_in_m4():
    """E21 (D115): narracja scen narratora w m4 w tempie okien, Vaerix 1,2× tempa fragmentu; t1 i m3 bez zmian."""
    scene = {'speed': None, 'group': 'a1_q1', 'category': 'narracja_fabularna'}
    assert B.piece_speed(scene, 'narrator', 'x', 'm4') == D.SCENE_SPEED == 1.4
    assert B.piece_speed(scene, 'narrator', 'x', 't1') is None and B.piece_speed(scene, 'kehli', 'x', 'm4') is None
    assert D.voice_speed('vaerix', 1.25, 'm4') == 1.5 and D.voice_speed('vaerix', None, 'm4') == 1.2
    assert D.voice_speed('vaerix', 1.25, 'm3') == 1.25 and D.voice_speed('brynn', 1.25, 'm4') == 1.25


def test_ability_records_from_weapon_and_trinket_models():
    """E16 (D101): nazwy i opisy zdolności broni i talizmanów jako kwestie z przełącznikiem 'zdolnosci'."""
    from lektor import abilities as A

    class Game:
        files = {'d3/weapons/sword': 1, 'd3/items': 2, 'd3/enemies': 3}

        def behaviours(self, name):
            weapon = {'KeyName': 'W_NAME', 'KeyDesc': 'W_DESC', 'Chance': 1, 'EffectTiming': 0, 'ShowPostAttackMessage': 1}
            trinket = {'KeyName': 'T_NAME', 'AbilityKey': 'T_DESC', 'AbilityType': 2}
            return {'d3/weapons/sword': [(None, weapon, 'X'), (None, weapon, 'X')], 'd3/items': [(None, trinket, 'Y')],
                    'd3/enemies': [(None, dict(weapon, KeyName='E_NAME'), 'Z')]}[name]
    terms = {k: {'text': 'Tekst %s.' % k} for k in ('W_NAME', 'W_DESC', 'T_NAME', 'E_NAME')}
    assert A.keys(Game()) == [('T_NAME', 'T_DESC'), ('W_NAME', 'W_DESC')]
    recs = A.records(Game(), terms, {'W_DESC'})
    assert [r['key'] for r in recs] == ['T_NAME', 'W_NAME']        # w bazie już jest, bez tekstu: pominięte
    assert {r['toggle'] for r in recs} == {'zdolnosci'} and {r['voice'] for r in recs} == {'narrator'}
