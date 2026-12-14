"""Zakres wydań. M1 (D15): prolog, Q1 i scena „Welcome Home”, wrogowie Q1 i z losowania (E1), grafy systemowe.
M2 (D62, D66): M1 oraz scenariusze i wydarzenia dostępne w kampanii, podróże aktu 1, miasto i opisy celów na mapie.
M3 (E14, D83): cała gra, czyli M2 i wszystkie pozostałe grafy aktów 1 i 2. Grupa to misja albo wydarzenie
(paczka generowania OmniVoice), z nazwy bundla i grafu.

Klucz trafia do pierwszej grupy wydania. Kwestie to tylko teksty okien (komunikat, opcja wyboru, cel misji);
klucze z warunków i akcji grafów odpadają, a klucze wstawiane w luki {n} trafiają do inwentarza wartości.
Od M2 inwentarz czyta też argumenty węzłów łupu, testów i celów (D49).
"""
import re
from collections import defaultdict

from . import game as G

Q1_BUNDLE = 'd3/quests/box1/story/q1'
STORY_PREFIX = 'TANGERINE Q1 '
WELCOME_PREFIX = 'TANGERINE Welcome Home'
CUTSCENE_ID = 'CUTSCENE_01'
# Wrogowie z losowania widziani w sesji E1 (D15, D30): klucze nazw z argumentów EntityName.
RANDOM_ENEMY_NAMES = ('ENEMY_BANDIT_1_SING', 'ENEMY_ZEALOT_1_SING', 'ENEMY_FAE_SING', 'ENEMY_WOLF_1_SING')
# Nazwy wrogów w argumentach EntityName widziane w E1, których nie ma w modelach wrogów z zakresu (boss).
E1_ENTITY_NAMES = RANDOM_ENEMY_NAMES + ('ENEMY_BERSERKER_SING', 'ENEMY_BLOOD_SISTER_1_SING')
# Argumenty dodawane przez kod gry, nie przez graf (E1): klucz → argumenty.
CODE_ARGS = {'DEFAULT_SPAWN_ENEMY_MULTI': [{'type': 'EntityName', 'ref': None}]}
# Kwestie spoza grafów, które gra wybiera w kodzie: klucz → kwestia o tych samych argumentach (łup z kilku pozycji, D51).
CODE_TWINS = {'DEFAULT_GET_TREASURE_MULTI': 'DEFAULT_GET_TREASURE_SINGLE'}
GROUPS = ('cutscene_01', 'story_q1', 'welcome_home', 'scene_q1', 'enemies', 'system')
# Scenariusz: bundel sceny i przedrostek grafów wstępu, zakończeń i podróży w d3/act1.
QUESTS = {'q6': ('d3/quests/box1/story/q6', 'TANGERINE Q6 '), 'q7': ('d3/quests/box1/story/q7', 'TANGERINE Q7 '),
          'q8': ('d3/quests/box1/story/q8', 'TANGERINE Q8 ')}
# Sceny i wydarzenia z d3/act1 (grafy Arrival DT w d3/narrativeevents tylko je wywołują).
SCENES = {'pre_q678': 'TANGERINE Story Scene Triage Pre Q678', 'event_e5b': 'TANGERINE EVENT 5B ',
          'event_ec3': 'TANGERINE Event Now Lets Find Out', 'event_ec1': 'TANGERINE Event The Orcs of Forthyn',
          'event_e6a': 'TANGERINE Event 6A Put to Rest', 'event_e7a': 'TANGERINE Event 7A Not for Teacher',
          'event_e8a': 'TANGERINE Event 8A The Runestone', 'event_e8b': 'TANGERINE Event 8B The Gates of Thelgrim',
          'event_ec2': 'TANGERINE Event Crime Sometimes Pays', 'event_ec4': 'TANGERINE Event The Spreading Mists',
          'event_sq1a': 'TANGERINE Event SQ1A A Dark Mirror', 'event_e5a': 'TANGERINE Event 5A The Dragon Eggs',
          'pre_q9': 'TANGERINE Story Scene Pre Q9'}
RELEASE_GROUPS = {'m1': (), 'm2': (*QUESTS, *SCENES, 'travel_act1', 'town', 'map')}
RELEASE_GROUPS['m3'] = RELEASE_GROUPS['m2']     # plus grupy z m3_sources
# Paczka testowa E16 (D101): Q1 i Q2 z otoczeniem. Generowanie i ocena t1 obejmują tylko fragmenty tych grup.
TEST_GROUPS = {'t1': ('story_q1', 'welcome_home', 'scene_q1', 'a1_q2', 'map', 'town', 'city', 'travel_act1',
                      'a1_event_2a', 'a1_event_2b', 'enemies', 'gear', 'system')}
# Reguły t1 (D101–D106): głosy postaci w oknach narratora, jedno tempo narratora, okno ataku. t1 w zakresie testu,
# m4 (produkcja, D107) w całej grze (None).
T1_RULES = {'t1': TEST_GROUPS['t1'], 'm4': None}


def t1_rules(release, group=None):
    """Czy w wydaniu (i grupie) obowiązują reguły t1."""
    if release not in T1_RULES:
        return False
    groups = T1_RULES[release]
    return groups is None or group is None or group in groups
DESTINATIONS = (('d3/coreset/data', 'QuestModel', '_keyName', '_descKey'),
                ('d3/narrativeevents', 'NarrativeEventModel', '_keyName', '_keyDesc'),
                ('d3/dle04/data', 'QuestModel', '_keyName', '_descKey'))
# M3: sceny deweloperskie poza zakresem; kolejność grup w bazie (przedrostek nazwy grupy, potem numer).
M3_SKIP = ('d3/quests/enemy tool', 'd3/quests/obstacle course')
M3_ORDER = ('a1_q', 'a1_sq', 'a1_event_', 'a1_scene_', 'a1_other', 'city', 'travel_act1', 'town', 'a2_q', 'a2_se', 'a2_ss',
            'a2_other', 'city_act2', 'travel_act2', 'town_act2', 'a2_terrain', 'events', 'gear', 'enemies', 'system')
LOOT_TEMPLATES = ('GAIN_PHYSICAL_TREASURE', 'GAIN_DIGITAL_TREASURE', 'NO_ITEM_BACKUP', 'NO_RECIPE_BACKUP', 'CONSUMABLE_BACKUP',
                  'CONSUMABLE_BACKUP_MULTIPLE', 'REMOVE_ENTITY', 'UI_GOLD', 'UI_RECIPE')
LOOT_BUNDLES = ('d3/items', 'd3/loot', 'd3/recipes')
LOOT_MODELS = {'ArmorModel', 'ConsumableModel', 'TrinketModel', 'CraftingMaterialModel', 'WeaponPartsModel', 'LootModel',
               'RecipeModel', 'SkillModel',     # okno nagrody wymienia też nowe umiejętności bohaterów
               'LegendModel', 'CompanionModel'}     # nagrody za wyzwanie (FeatsController.UnlockReward, l14)
OBJECTIVE_PREFIXES = ('Q1_OBJECTIVE_', 'Q8_OBJECTIVE_', 'Q_FOF_OBJECTIVE_', 'Q_LISB_OBJECTIVE_')
# EnemyThemeTraits (flagi) do kryteriów losowania wrogów (EnemyFilter).
THEMES = {'Undead': 4, 'Dragonkind': 8, 'Uthuk': 0x10, 'UndeadFaction': 0x80000, 'UthukFaction': 0x100000,
          'DragonFaction': 0x200000, 'BaronialFaction': 0x400000}

HEROES = {'BRYNN': 'brynn', 'SYRUS': 'syrus', 'GALADEN': 'galaden', 'VAERIX': 'vaerix', 'KEHLI': 'kehli',
          'CHANCE': 'chance'}
CHARACTER_VOICES = {**HEROES, 'BLOOD_SISTER': 'nekrul', 'BARONESS_ADELYNN': 'adelynn', 'RONAN': 'ronan',
                    'ASTARRA': 'astarra', 'KATHRYN': 'kathryn', 'LTRAND': 'ltrand', 'MASTERBRULI': 'bruli',
                    'DRAGON_HYBRID': 'xenith', 'HERBIE': 'herbie', 'ELDERMOK': 'mok', 'OUTLAWPRINCE': 'outlaw',
                    'MASTERGALGORAZ': 'galgoraz', 'MASTERFLINT': 'flint'}
# Postacie bez dubbingu spoza M2 (E14, D83), obsada w docs/CASTING.md. Warianty mówcy (cień, „zły” Gilliam) czytają
# głosem postaci bazowej. voice_for sprawdza je po CHARACTER_VOICES, więc głosy kluczy M1 i M2 się nie zmieniają.
M3_VOICES = {'BARONESSMAGRIT': 'magrit', 'ALYS': 'alys', 'GREIGORY': 'greigory', 'BUTTON': 'button', 'LAUREL': 'laurel',
             'ARDEN': 'arden', 'VETA': 'veta', 'TREVALYN': 'trevalyn', 'SIRBALTHAIN': 'balthain',
             'COUNTESSDUCARD': 'ducard', 'WAIQAR': 'waiqar', 'MORANT': 'morant', 'PRYOR': 'pryor',
             'DELPHYNDRA': 'delphyndra', 'NARA': 'nara', 'GRACE': 'grace', 'MEZA': 'meza', 'DRYS': 'drys',
             'BARONZACHARETH': 'zachareth', 'RENEYR': 'reneyr', 'SHADOW_RENEYR': 'reneyr', 'GREYSDON': 'greysdon',
             'NAVOTH': 'navoth', 'LEVIRAX': 'levirax', 'GILLIAM': 'gilliam', 'GILLIAM_EVIL': 'gilliam',
             'VRASKHAR': 'vraskhar', 'CHANCE_SHADOW': 'chance'}
HERO_NAME_KEYS = ['HERO_%s_NAME' % h for h in HEROES]
UPPER = re.compile(r'^[A-Z][A-Z0-9_]{3,}$')
LIST_VARIABLE = 'NodeCanvas.Framework.Variable`1[[System.Collections.Generic.List`1[[System.String'
# Luka z kluczem zdolności obronnej wroga, którą ustawia kod ataku (EnemyModel.GetDefenseKey, D98).
DEFENSE_VAR = '_currdefensekey'
# Podglądy, które kod gry pokazuje bez klucza w obiekcie (GameInteractable: DefaultPreview, płonący teren), D103.
CODE_PREVIEWS = ('DEFAULT_EXPLORE_PREVIEW', 'TERRAIN_BURNING_INSPECT')
# Nagłówki okna ukończonego wyzwania (UIFeatsDialog; po nich companion czyta nagrodę jak listę łupu, l14).
FEAT_HEADERS = ('UI_FEAT_COMPLETED', 'UI_FEAT_REPLACED')
GIVE_TREASURE = 'FFG.D3.DTNodes.GiveTreasure'


def voice_for(category, speakers):
    """Głos kwestii: mówca dialogu albo narrator (VARIABLE_HERO: D17, komunikaty systemowe: D36)."""
    if category == 'dialog':
        ids = [s.replace('STORY_CHARACTER_', '') for s in speakers]
        for i in ids:
            if i.startswith('VARIABLE_HERO'):
                return 'narrator'
            if i in CHARACTER_VOICES:
                return CHARACTER_VOICES[i]
        for i in ids:
            if i in M3_VOICES:
                return M3_VOICES[i]
        return 'inny' if ids else 'narrator'
    return 'narrator'


def m3_group(bundle, owner):
    """Grupa M3 grafu: misja (a1_q2, a1_sq1, a2_q1), wydarzenie, scena albo rodzaj treści; None poza zakresem."""
    tail = bundle.rsplit('/', 1)[-1]
    if bundle in M3_SKIP or not bundle.startswith('d3/'):
        return None
    if bundle.startswith('d3/quests/box1/story/'):
        return 'a1_' + tail
    if bundle.startswith('d3/quests/box1/side/'):
        return 'a1_sq' + tail[1:]
    if bundle.startswith('d3/quests/dle04/story/'):
        return 'a2_' + tail
    if bundle == 'd3/act1':
        m = re.match(r'TANGERINE (?:Q\d+_Q(\d+) Transition|Post Q(\d+))', owner)
        if m:
            return 'a1_q' + (m.group(1) or m.group(2))
        m = re.match(r'TANGERINE (S?Q)(\d+) ', owner)
        if m:
            return 'a1_%s%s' % (m.group(1).lower(), m.group(2))
        m = re.match(r'TANGERINE EVENT (\w+)', owner, re.I)
        if m:
            return 'a1_event_' + m.group(1).lower()
        m = re.match(r'TANGERINE Story Scene (.+)', owner)
        if m:
            return 'a1_scene_' + re.sub(r'\W+', '_', m.group(1).replace('(Imported)', '').lower()).strip('_')
        return 'city' if owner.startswith('TANGERINE City Event') else 'a1_other'
    if bundle == 'd3/act2':
        m = re.match(r'A2 Q(\d+)', owner)
        if m:
            return 'a2_q%d' % int(m.group(1))
        m = re.match(r'A2 S([ES])(\d+)', owner)
        if m:
            return 'a2_s%s%s' % (m.group(1).lower(), m.group(2))
        return 'town_act2' if 'WorldMap' in owner else 'a2_other'
    if bundle == 'd3/cityevents':
        return 'city_act2' if owner.startswith(('A2', 'Act 2')) else 'city'
    if bundle == 'd3/travelevents':
        return 'travel_act2' if owner.startswith('Act 2') else 'travel_act1'
    if bundle.startswith('d3/worldmap/'):
        return 'town_act2' if bundle.endswith('act2') else 'town'
    if bundle == 'd3/narrativeevents':
        return 'events'
    if bundle.startswith('d3/dle04/'):
        return 'a2_terrain'
    if bundle.startswith(('d3/coreset/', 'd3/weapons/')) or bundle == 'd3/items':
        return 'gear'
    if bundle.startswith('d3/enemies/'):
        return 'enemies'
    return 'system' if bundle in ('d3/gamereq', 'd3/ui') else None


def m3_rank(group):
    """Kolejność grupy M3: przedrostek z M3_ORDER, numer misji albo wydarzenia, reszta nazwy."""
    for i, prefix in enumerate(M3_ORDER):
        if group.startswith(prefix):
            m = re.match(r'(\d*)(.*)', group[len(prefix):])
            return i, int(m.group(1) or 0), m.group(2)
    return len(M3_ORDER), 0, group


def m3_sources(game, taken):
    """[(grupa, grafy)] całej gry poza grafami już wziętymi przez M1 i M2 (taken: skróty grafów)."""
    out = defaultdict(list)
    for name in sorted(game.files):
        for gr in game.graphs(name) if name.startswith('d3/') and name not in M3_SKIP else ():
            group = m3_group(name, gr['owner'])
            if group and gr['hash'] not in taken:
                taken.add(gr['hash'])
                out[group].append(gr)
    return sorted(out.items(), key=lambda x: m3_rank(x[0]))


def var_id(name):
    """Nazwa zmiennej blackboardu bez prefiksu globalnego („@Global_BB/x”, „Quest_BB/x” → „x”)."""
    return (name or '').lstrip('@').rsplit('/', 1)[-1].strip().lower()


def is_name_var(name):
    """Zmienna z imieniem gracza albo bohatera (E1: playerName, Hero Name, Hero On Watch Name → HERO_*_NAME)."""
    v = var_id(name)
    return 'name' in v and not any(w in v for w in ('enemy', 'terrain', 'item', 'dest'))


def string_assignments(v, out, names, lists=False, loot=None):
    """Zmienne tekstowe w grafie: klucze ustawiane przez SetStringKey i SetVariable<string> → out[zmienna],
    zmienne z imieniem gracza (GetPlayerStringField Name) → names. lists (m3, D98): także zawartość list
    tekstowych blackboardu, z których gra losuje klucz luki ListOfKeys. loot (m3, D103): zmienne z kluczem
    pierwszego przedmiotu łupu (GiveTreasure._outputFirstKey)."""
    if isinstance(v, dict):
        t = v.get('$type', '')
        if lists and t.startswith(LIST_VARIABLE) and isinstance(v.get('_value'), list):
            out[var_id(v.get('_name'))] |= {s for s in v['_value'] if isinstance(s, str)}
        if loot is not None and t == GIVE_TREASURE and v.get('_outputKeyEnabled'):
            loot.add(var_id((v.get('_outputFirstKey') or {}).get('_name')))
        if t == 'FFG.Core.Tasks.SetStringKey':
            out[var_id((v.get('_valueA') or {}).get('_name'))].add(v.get('_pendingKey'))
        elif t.startswith('NodeCanvas.Tasks.Actions.SetVariable`1[[System.String'):
            b = v.get('valueB') or {}
            if isinstance(b.get('_value'), str):
                out[var_id((v.get('valueA') or {}).get('_name'))].add(b['_value'])
        elif t == 'FFG.D3.Tasks.GetPlayerStringField' and v.get('_field') == 'Name':
            names.add(var_id((v.get('_resultString') or {}).get('_name')))
        for x in v.values():
            string_assignments(x, out, names, lists, loot)
    elif isinstance(v, list):
        for x in v:
            string_assignments(x, out, names, lists, loot)


def merged_args(main, rs):
    """Argumenty głównego węzła; „refs” zbiera odwołania z tej samej pozycji we wszystkich węzłach z kluczem
    (OBJECTIVE_UPDATED dostaje w różnych węzłach różne klucze celów)."""
    return [dict(a, refs=sorted({r['args'][i]['ref'] for r in rs
                                 if i < len(r['args']) and r['args'][i]['type'] == a['type'] and r['args'][i]['ref']}))
            for i, a in enumerate(main.get('args') or [])]


def all_args(rs):
    """Argumenty ze wszystkich węzłów z kluczem (D49). Węzeł łupu bywa bez typu i bez klucza na pierwszej pozycji,
    a cel misji ma argumenty w zadaniu SetObjective, więc typ i odwołania zbieramy z każdego węzła."""
    lists = [r['args'] or r.get('objective_args') or [] for r in rs]
    out = []
    for i in range(max(map(len, lists), default=0)):
        at = [a[i] for a in lists if i < len(a)]
        refs = sorted({a['ref'] for a in at if a['ref']})
        out.append({'type': next((a['type'] for a in at if a['type']), None), 'ref': refs[0] if refs else None, 'refs': refs})
    return out


def quest_loc(bundle, owner=''):
    """Bundel lokalizacji misji (qloc/…), którą gra dodaje przy wczytaniu misji grafu; None poza misją (E24)."""
    m = re.match(r'd3/quests/(box1|dle04)/(story|side)/[qs](\d+)$', bundle or '')
    if m:
        act, kind, n = m.groups()
        if act == 'dle04':
            return 'qloc/act2/act2_quest_' + n
        return 'qloc/act1/%s_quest_%s%s' % (kind, n, '_s' if (kind, n) == ('story', '4') else '')
    group = m3_group(bundle, owner) if bundle in ('d3/act1', 'd3/act2') else None
    m = re.fullmatch(r'a([12])_(s?)q(\d+)', group or '')
    if not m:
        return None
    if m.group(1) == '2':
        return 'qloc/act2/act2_quest_' + m.group(3)
    return 'qloc/act1/%s_quest_%s%s' % ('side' if m.group(2) else 'story', m.group(3), '_s' if m.group(3) == '4' and not m.group(2) else '')


def loc_tag(loc):
    """Znacznik wersji kwestii z lokalizacji misji: story_quest_10 → q10, side_quest_1 → sq1, act2_quest_3 → a2q3."""
    m = re.match(r'(story|side|act2)_quest_(\d+)', loc.rsplit('/', 1)[-1])
    return {'story': 'q', 'side': 'sq', 'act2': 'a2q'}[m.group(1)] + m.group(2)


def quest_texts(term, rs):
    """(tekst bazowy, {bundel qloc: tekst innej wersji}) klucza z różnymi tekstami w lokalizacjach misji (E24).
    Tekst bazowy to tekst misji pierwszego węzła z kluczem (bez niego tekst gry), wersje to pozostałe różne teksty."""
    quest = term.get('quest') or {}
    # Gra szuka klucza w źródłach w kolejności dodania (LocalizationManager.TryGetTranslation): tekst z tabel gry
    # wygrywa z lokalizacją misji, a między misjami wygrywa misja wczytana w sesji najwcześniej.
    if len(set(quest.values()) | {term['text']}) < 2 or any(not s.startswith('i2:') for s in term['sources']) \
            or len(quest) < sum(s.startswith('i2:') for s in term['sources']):
        return term['text'], {}
    own = next((loc for loc in (quest_loc(r.get('bundle'), r.get('owner')) for r in rs) if loc in quest), None)
    base = quest[own] if own else term['text']
    seen, out = {base}, {}
    for loc in sorted(quest, key=lambda x: (len(x), x)):
        if quest[loc] not in seen:
            seen.add(quest[loc])
            out[loc] = quest[loc]
    return base, out


def theme_mask(names):
    return sum(THEMES.get(n.strip(), 0) for n in (names or '').split(','))


def random_pool(graphs, enemies):
    """Wrogowie, których mogą wylosować węzły SpawnRandomEnemies z grafów (kryteria motywu, EnemyFilter)."""
    out = set()
    for gr in graphs:
        for n in gr['graph'].get('nodes', []):
            crit = n.get('_criteria')
            if not isinstance(crit, dict):
                continue
            any_of, none_of = theme_mask(crit.get('ThemeAny')), theme_mask(crit.get('ThemeExclude'))
            out |= {e for e, v in enemies.items() if v['random'] and (not any_of or v['theme'] & any_of)
                    and not v['theme'] & none_of}
    return out


def sources(game, act1, group):
    """Grafy grupy spoza M1."""
    if group in QUESTS:
        bundle, prefix = QUESTS[group]
        return list(game.graphs(bundle)) + [gr for gr in act1 if gr['owner'].startswith(prefix)]
    if group in SCENES:
        return [gr for gr in act1 if gr['owner'].startswith(SCENES[group])]
    if group == 'travel_act1':
        return [gr for gr in game.graphs('d3/travelevents') if not gr['owner'].startswith('Act 2')]
    if group == 'town':
        return list(game.graphs('d3/worldmap/act1')) + [gr for gr in act1 if gr['owner'] == 'WorldMapDT']
    return []


def release_acts(release):
    """Akty gry w wydaniu (pole _act modeli: 0 = akt 1, 1 = akt 2)."""
    return (0, 1) if release == 'm3' else (0,)


def destination_keys(game, terms, acts=(0,)):
    """(klucz nazwy, klucz opisu) celów z panelu mapy (D55 pkt 5) w podanych aktach."""
    for bundle, cls, name, desc in DESTINATIONS:
        for _, t, c in game.behaviours(bundle):
            if c == cls and t.get('_act') in acts:
                yield tuple(k if k and (terms.get(k) or {}).get('text') else None for k in (t.get(name), t.get(desc)))


def unique_enemy_names(enemies, chosen):
    """Nazwy wrogów bez klucza ENEMY_…_SING (golem z Q2, bossowie z imieniem): gra wstawia je w EntityName
    i w polecenie usunięcia wroga na liście łupu (REMOVE_ENTITY, sesja 3 t1)."""
    out = set()
    for e in chosen:
        keys = enemies[e]['keys']
        if not any(k.endswith('_SING') for k in keys):
            out |= {k for k in keys if not re.search(r'DEFEND|_PLUR$|_SPAWN_GROUP$', k)}
    return out


def feat_names(game, terms):
    """{klucz opisu wyzwania: nazwa}: pogrubiona część FEAT_*_DESC, jak FeatModel.GetLocalizedFeatName (l16)."""
    out = {}
    for bundle in sorted(b for b in game.files if b.startswith('d3/heroes/')):
        for _, t, cls in game.behaviours(bundle):
            key = t.get('DescriptionKey') if cls == 'FeatModel' else None
            m = re.search(r'<b>(.*?)</b>', (terms.get(key) or {}).get('text') or '', re.S) if key else None
            if m and m.group(1).strip():
                out[key] = m.group(1).strip()
    return out


def loot_keys(game, terms, acts=(0,)):
    """Klucze tekstów listy łupu (D51): szablony z GiveTreasure i nazwy tego, co gra może dać w podanych aktach."""
    keys = set(LOOT_TEMPLATES) | set(HERO_NAME_KEYS)
    extra = (b for b in game.files if b.startswith('d3/weapons/') or
             (b.startswith('d3/heroes/') and (1 in acts or not b.endswith('_act2'))))
    for bundle in LOOT_BUNDLES + tuple(extra):
        for _, t, cls in game.behaviours(bundle):
            if cls in LOOT_MODELS and t.get('_act') in acts:
                keys |= {k for k in (t.get('KeyName'), t.get('_id')) if k}
    return sorted(k for k in keys if (terms.get(k) or {}).get('text'))


def collect(game, terms, release='m1', only=None):
    """Zakres wydania: (rekordy kwestii, inwentarz kluczy wartości dla luk, informacje o źródłach).
    only: grupy spoza M1, gdy nie wszystkie (test cyklu na jednym wydarzeniu, D63)."""
    extra = [g for g in RELEASE_GROUPS[release] if not only or g in only]
    group_of, refs = {}, defaultdict(list)
    var_keys, name_vars, loot_vars = defaultdict(set), set(), set()
    taken = set()

    loc_group = {}      # E24: bundel lokalizacji misji → grupa wydania jej grafów (q8 z M2, a1_q5 z M3)

    def take(gr, group):
        taken.add(gr['hash'])
        loc_group.setdefault(quest_loc(gr['bundle'], gr['owner']), group)
        for ln in G.graph_lines(gr, terms):
            group_of.setdefault(ln['key'], group)
            refs[ln['key']].append(ln)
        string_assignments(gr['graph'], var_keys, name_vars, lists=release == 'm3',
                           loot=loot_vars if release == 'm3' else None)

    cutscene = [k for k in game.cutscene_keys(CUTSCENE_ID) if k in terms]
    for k in cutscene:
        group_of.setdefault(k, 'cutscene_01')
    act1 = list(game.graphs('d3/act1'))
    for gr in act1:
        if gr['owner'].startswith(STORY_PREFIX):
            take(gr, 'story_q1')
    for gr in act1:
        if gr['owner'].startswith(WELCOME_PREFIX):
            take(gr, 'welcome_home')

    q1 = list(game.graphs(Q1_BUNDLE))
    q1_refs = set().union(*(gr['refs'] for gr in q1)) if q1 else set()
    q1_strings = {s for gr in q1 for s in G.walk_strings(gr['graph']) if UPPER.match(s)}
    q1_strings |= {s for _, t, _ in game.behaviours(Q1_BUNDLE) for s in G.walk_strings(t) if UPPER.match(s)}
    for gr in q1:
        take(gr, 'scene_q1')

    enemies = game.enemy_models(terms)
    chosen = sorted(e for e, v in enemies.items()
                    if e in q1_strings or v['ref'] in q1_refs or set(v['keys']) & set(RANDOM_ENEMY_NAMES))
    for bundle in sorted({enemies[e]['bundle'] for e in chosen}):
        for gr in game.graphs(bundle):
            take(gr, 'enemies')
    for gr in game.graphs('d3/gamereq'):
        take(gr, 'system')

    if extra:
        for k in CODE_TWINS:
            group_of.setdefault(k, 'system')
    extra_graphs = []
    for group in extra:
        graphs = sources(game, act1, group)
        extra_graphs += graphs
        for gr in graphs:
            take(gr, group)
    if 'map' in extra:
        destinations = list(destination_keys(game, terms, release_acts(release)))
        for k in (k for pair in destinations for k in pair if k):
            group_of.setdefault(k, 'map')
        var_keys['destname'] |= {name for name, _ in destinations if name}     # pytanie o cel podróży (GO_TO_DESTINATION)
    extra_strings = {s for gr in extra_graphs for s in G.walk_strings(gr['graph']) if UPPER.match(s)}
    if extra_graphs:
        extra_refs = set().union(*(gr['refs'] for gr in extra_graphs))
        added = {e for e, v in enemies.items() if e in extra_strings or v['ref'] in extra_refs} | random_pool(extra_graphs, enemies)
        for bundle in sorted({enemies[e]['bundle'] for e in added} - {enemies[e]['bundle'] for e in chosen}):
            for gr in game.graphs(bundle):
                take(gr, 'enemies')
        chosen = sorted(set(chosen) | added)

    # M3: reszta gry. Klucze M1 i M2 zachowują kategorię, mówców i grupę z wcześniejszych grafów (te same fragmenty),
    # a nowe odwołania uzupełniają tylko argumenty luk.
    m3_order, before = [], {k: list(v) for k, v in refs.items()}
    if release == 'm3':
        for group, graphs in m3_sources(game, taken):
            if only and group not in only:
                continue
            m3_order.append(group)
            extra_graphs += graphs
            for gr in graphs:
                take(gr, group)
        extra_strings |= {s for gr in extra_graphs for s in G.walk_strings(gr['graph']) if UPPER.match(s)}
        chosen = sorted(enemies)
        if not only:
            # D98: podglądy obiektów spoza grafów i opisy zdolności obronnych wrogów w luce okna ataku
            quest_group = {b: g for g, (b, _) in QUESTS.items()}
            quest_group[Q1_BUNDLE] = 'scene_q1'
            known = set(GROUPS + RELEASE_GROUPS[release]) | set(m3_order)
            for bundle, owner, key in game.previews(terms):
                group = quest_group.get(bundle) or m3_group(bundle, owner)
                if group and group not in known:
                    known.add(group)
                    m3_order.append(group)
                if group and key not in group_of:
                    group_of[key] = group
                    refs[key].append({'key': key, 'role': 'message', 'node_type': 'PreviewKey',
                                      'kind': G.source_kind(bundle), 'bundle': bundle, 'owner': owner, 'graph': None,
                                      'seq': None, 'conds': [], 'speakers': [], 'args': []})
            # E22: także obrony wrogów z misji (np. ENEMY_Q7_XENITH_DEFEND), nie tylko ENEMY_DEFEND_*
            var_keys[DEFENSE_VAR] |= {k for k in terms if k.startswith('ENEMY_DEFEND_') or re.match(r'ENEMY_\w+_DEFEND$', k)}
            # D103: podglądy wybierane w kodzie gry i luki z kluczem przedmiotu z łupu
            for key in CODE_PREVIEWS:
                if key not in group_of and (terms.get(key) or {}).get('text'):
                    group_of[key] = 'system'
                    refs[key].append({'key': key, 'role': 'message', 'node_type': 'PreviewKey', 'kind': 'quest',
                                      'bundle': None, 'owner': 'GameInteractable', 'graph': None, 'seq': None,
                                      'conds': [], 'speakers': [], 'args': []})
            for key in FEAT_HEADERS:
                if key not in group_of and (terms.get(key) or {}).get('text'):
                    group_of[key] = 'system'
                    refs[key].append({'key': key, 'role': 'message', 'node_type': 'FeatDialog', 'kind': 'system',
                                      'bundle': None, 'owner': 'UIFeatsDialog', 'graph': None, 'seq': None,
                                      'conds': [], 'speakers': [], 'args': []})
            items = set(loot_keys(game, terms, release_acts(release))) - set(LOOT_TEMPLATES) - set(HERO_NAME_KEYS)
            for v in loot_vars:
                var_keys[v] |= items

    records = []
    for key, group in group_of.items():
        term = terms.get(key) or {}
        if not term.get('text'):
            continue
        rs = before.get(key) or refs.get(key, [])
        if group == 'cutscene_01' and not rs:
            cat = 'napisy_cutscenek'
        elif group == 'map':
            cat = 'opis_misji'
        elif rs:
            cat = min((G.category(r) for r in rs), key=G.CATEGORY_PRIORITY.index)
        else:
            cat = G.fallback_category(term)
        speakers = sorted({s for r in rs for s in r['speakers']})
        main = next((r for r in rs if r['role'] == 'message' and r['args']), rs[0] if rs else {})
        text, variants = quest_texts(term, refs.get(key, [])) if release == 'm3' else (term['text'], {})
        records.append({
            'key': key, 'group': group, 'category': cat, 'text_raw': text,
            'speakers': [s.replace('STORY_CHARACTER_', '') for s in speakers],
            'voice': voice_for(cat, speakers),
            'hero_variant': sorted({c for r in rs for c in r['conds'] if c.startswith('HERO:')}),
            'role': main.get('role', 'model'), 'node_type': main.get('node_type'),
            'owner': main.get('owner'), 'seq': main.get('seq'),
            'args': (all_args(refs.get(key, [])) if release != 'm1' else merged_args(main, rs)) or CODE_ARGS.get(key, []),
            'tts': 0 if cat == 'napisy_cutscenek' else 1,  # przerywniki mają dubbing (D14)
        })
        # E24: ten sam klucz ma w lokalizacjach misji różne teksty (OBJECTIVE_01 w Q5 i Q10–Q12). Wersja KLUCZ@misja
        # dla każdego innego tekstu; companion wybiera wersję po tekście okna.
        for loc, vtext in variants.items():
            vrs = [r for r in refs.get(key, []) if quest_loc(r.get('bundle'), r.get('owner')) == loc]
            records.append(dict(records[-1], key='%s@%s' % (key, loc_tag(loc)), group=loc_group.get(loc, group),
                                text_raw=vtext, args=all_args(vrs) or records[-1]['args']))
    by_key = {r['key']: r for r in records}
    for key, twin in CODE_TWINS.items():
        if key in by_key and twin in by_key:
            by_key[key]['args'] = by_key[twin]['args']
    order = {g: i for i, g in enumerate(GROUPS + RELEASE_GROUPS[release] + tuple(m3_order))}
    records.sort(key=lambda r: (order[r['group']], r['owner'] or '', r['seq'] if r['seq'] is not None else 1e9, r['key']))

    # Inwentarz wartości luk (D16). E1: EntityName to forma pojedyncza nazwy wroga, u bossa z aliasem
    # w nawiasie („ENEMY_…_SING (Q1_BOSS_NAME)”); zmienne tekstowe dostają klucze, najczęściej HERO_*_NAME.
    entity = sorted({k for e in chosen for k in enemies[e]['keys'] if re.match(r'^ENEMY_.*_SING$', k)} |
                    {k for k in E1_ENTITY_NAMES if k in terms} |
                    (unique_enemy_names(enemies, chosen) if release == 'm3' else set()))
    boss = r'^(A\d)?Q\d+_BOSS_NAME$' if release == 'm3' else r'^Q\d+_BOSS_NAME$'
    entity += sorted(s for s in q1_strings | extra_strings if re.match(boss, s) and s in terms)
    if release == 'm3':     # cele wszystkich misji obu aktów (A2Q3_…, Q10_…, Q_LISB_…, SQ1_…)
        objective_keys = {k for k in terms if re.match(r'^(A\d)?S?Q[A-Z0-9_]*_OBJECTIVE', k)}
    else:
        objective_keys = {k for k in terms if k.startswith(OBJECTIVE_PREFIXES if extra else 'Q1_OBJECTIVE_')}
    values = {
        'entity': entity + HERO_NAME_KEYS,
        'vars': {v: sorted(k for k in ks if k in terms) for v, ks in var_keys.items()},
        'name_vars': sorted(name_vars),
        'objectives': sorted({k for k, rs in refs.items() if any(r['role'] == 'objective' for r in rs)} | objective_keys),
    }
    info = {'enemies': chosen, 'q1_graphs': len(q1), 'cutscene_keys': len(cutscene), 'groups': extra + m3_order}
    if release != 'm1':     # VARIABLE_HERO (D17): wersja w głosie każdego bohatera, companion wybiera po mówcy
        records += [dict(r, key='%s#%s' % (r['key'], hero), voice=hero) for r in records
                    if r['category'] == 'dialog' and any(s.startswith('VARIABLE_HERO') for s in r['speakers'])
                    for hero in HEROES.values()]
    return records, values, info


def slot_keys(arg_type, arg, line_key, values):
    """Klucze, które mogą trafić w lukę; pusta lista, gdy wartość znana dopiero w grze."""
    if arg_type in ('EntityName', 'EnemyNameWithArticle'):
        return values['entity']
    if arg_type not in ('VariableString', 'LocalizationKey', 'ListOfKeys'):
        return []
    keys = []
    for ref in arg.get('refs') or [arg.get('ref')]:
        if not ref:
            continue
        if var_id(ref) in values['name_vars'] or is_name_var(ref):
            keys += HERO_NAME_KEYS
        if values['vars'].get(var_id(ref)):
            keys += values['vars'][var_id(ref)]
        elif arg_type == 'LocalizationKey' and UPPER.match(ref):
            keys.append(ref)  # klucz wpisany wprost w argument
    if not keys and line_key.startswith('OBJECTIVE_'):
        keys = values['objectives']  # OBJECTIVE_UPDATED / OBJECTIVE_FINAL: bieżący cel misji (E1)
    return list(dict.fromkeys(keys))
