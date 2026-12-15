# Decyzje

Rejestr decyzji projektu. Każda pozycja ma datę, decyzję i uzasadnienie. Pytania jeszcze nierozstrzygnięte są w sekcji „Otwarte kwestie” na końcu.
Plan etapów: [PLAN.md](PLAN.md).

## Podjęte

### D01 · 2026-10-31 · Sposób użycia
**Decyzja:** Gramy w 4 osoby przy stole, na MacBooku Air M5 32 GB znajomego, z monitorem ultrawide. Gra pochodzi ze Steam. Development i testy robimy na Windows 11.
**Uzasadnienie:** Tak wygląda docelowa sesja. Na Windows jest kopia gry, GPU do generowania i środowisko analiz.

### D02 · 2026-10-31 · Zakres lektora
**Decyzja:** Lektor PL czyta wszystko: dialogi, narrację, zdarzenia, eksplorację, komunikaty gry i walki.
**Uzasadnienie:** Przy stole nikt nie powinien musieć czytać ekranu na głos.

### D03 · 2026-10-31 · Wyzwalanie i przerywanie
**Decyzja:**
- Docelowo lektor startuje automatycznie. Na start dopuszczamy prostsze warianty.
- Kliknięcie „Kontynuuj” w trakcie czytania przerywa bieżącą kwestię i zaczyna nową.
- Akceptowalne opóźnienie od wyświetlenia okna do startu audio to do 2–3 s.

**Uzasadnienie:** Gracze często klikają dalej, zanim lektor skończy. Kilka sekund opóźnienia nie psuje rozgrywki.

### D04 · 2026-10-31 · Reżyseria
**Decyzja:** Emocje i tempo zależą od kategorii kwestii: spokojna narracja, szybsze i głośniejsze okrzyki w walce. Bez efektów dźwiękowych i bez muzyki.
**Uzasadnienie:** Styl ma się zgadzać z treścią. Efekty i muzykę gra ma własne.

### D05 · 2026-10-31 · Silnik i tryb generowania
**Decyzja:**
- Silnik TTS ma być lokalny i darmowy; chmura to tylko plan B.
- Najpierw generujemy na GTX 1650 Ti.
- Kolejne misje dokładamy przyrostowo, nie wszystkie naraz.

**Uzasadnienie:** Brak kosztów i pełna kontrola nad danymi. Benchmark pokazał, że GTX 1650 Ti wystarcza do generowania wsadowego (`analysis/BENCH.md`).

### D06 · 2026-10-31 · Głosy
**Decyzja:**
- Narratora i bohaterów klonujemy z polskiego dubbingu gry, wyłącznie do użytku prywatnego.
- Pozostali mówcy dostają gotowe głosy.
- Na start potrzebujemy minimum: narratora, bohaterów, głosu „inny” i głosu systemowego.

**Uzasadnienie:**
- Odsłuch próbek z benchmarku: głosy postaci brzmią bardzo dobrze.
- Klonujemy tylko głosy z dubbingu tej gry, na potrzeby prywatnej rozgrywki.
- Głosów innych osób nie klonujemy bez ich zgody.

**Zmiana 2026-11-07:** ograniczenie do użytku prywatnego zastąpione przez D76 (publiczne wydania).

### D07 · 2026-10-31 · Mac
**Decyzja:** Na Macu akceptujemy BepInEx albo inny loader, o ile działa. Bez maszyny wirtualnej.
**Uzasadnienie:** Gra działa natywnie na arm64 (`analysis/MAC_REPORT.md`), a VM byłaby zbyt ciężka dla MacBooka Air przy stole.

### D08 · 2026-10-31 · Implementacja
**Decyzja:** Kod piszemy sami, stos technologiczny jest dowolny.
**Uzasadnienie:** Prywatny projekt bez zewnętrznych ograniczeń.

### D09 · 2026-10-31 · Wzorce w `.gitignore`
**Decyzja:** Wzorce `build/`, `dist/` i `models/` są zakotwiczone do katalogu głównego (`/build/`, `/dist/`, `/models/`). Wagi modeli nadal wyklucza ignorowanie rozszerzeń (`*.safetensors`, `*.pt` itd.) i katalogu `hf_cache/`.
**Uzasadnienie:** Wcześniejsze wzorce ukrywały też katalogi z kodem, np. `src/<pakiet>/models/`, co sprawdziłem przez `git check-ignore`.

### D10 · 2026-10-31 · Odtwarzanie przez companiona (n)
**Decyzja:**
- Plugin w grze tylko wysyła zdarzenia przez localhost: typ okna, otwarcie i zamknięcie, klucz, argumenty, wyrenderowany tekst, mówców, rozwiązany slot `VARIABLE_HERO` i czas.
- Zewnętrzny proces companion (Python) odtwarza audio, przerywa je, obsługuje cache, sklejanie i fallback oraz loguje pokrycie.

**Uzasadnienie:**
- Unity Audio jest wyłączone w obu buildach, a wstrzykiwanie do Wwise byłoby bardzo złożone.
- Mały plugin jest wspólny dla Windows i Maca.

### D11 · 2026-10-31 · Loader na Windows (o)
**Decyzja:** Na Windows używamy BepInEx 5 x86. Dodaje on `winhttp.dll`, `doorstop_config.ini` i `BepInEx/` obok exe gry; istniejących plików gry nie zmieniamy. Rdzeń pluginu działa bez Harmony i bez zależności od BepInEx (delegaty + polling, `MAC_REPORT.md`). BepInEx jest tylko cienkim adapterem.
**Uzasadnienie:**
- Aktualizacja i weryfikacja plików w Steam nie usuwają tych plików, a odinstalowanie to usunięcie trzech pozycji.
- `RuntimeInitializeOnLoads.json` odpada, bo Steam go nadpisuje.

### D12 · 2026-10-31 · Osobny Python dla projektu (q)
**Decyzja:**
- Projekt dostaje własny interpreter, instalowany przez uv (jest już w systemie). Na nim przebudowujemy `.venv`.
- Dla tego interpretera ustawiasz w panelu NVIDIA „CUDA – Sysmem Fallback Policy: Prefer No Sysmem Fallback”.
- Wsad generowania i tak pilnuje RTF i VRAM.

**Uzasadnienie:**
- `.venv\Scripts\python.exe` to tylko launcher. CUDA działa w bazowym `Python313\python.exe` (sprawdzone przez `Win32_Process`), więc profil dla `.venv` nie działa, a profil dla bazowego Pythona objąłby inne projekty.
- Bez fallbacku przekroczenie VRAM kończy się błędem OOM zamiast cichego spowolnienia (RTF ok. 13).

### D13 · 2026-10-31 · Kryteria zaliczenia testu (r)
**Decyzja:**
- Co najmniej 98% okien M1 ma audio.
- Pregenerowana kwestia startuje poniżej 0,5 s od wyświetlenia okna.
- Przerwanie po „Kontynuuj” zajmuje poniżej 0,3 s.
- Fallback na żywo nie wlicza się do opóźnienia.

**Uzasadnienie:** Rzadkie braki są akceptowalne. Opóźnienie ma być niezauważalne, z zapasem względem limitu 2–3 s z D03.

### D14 · 2026-10-31 · Przerywniki z dubbingiem bez TTS (j)
**Decyzja:** Napisy wszystkich 20 przerywników (115 kluczy, w tym CUTSCENE_01) nie dostają TTS. Companion je ignoruje, ale loguje do raportu pokrycia jako „oryginalne audio”.
**Uzasadnienie:** 17 polskich nagrań gry pokrywa wszystkie przerywniki, więc lektor zagłuszałby dubbing.

### D15 · 2026-10-31 · Zakres milestone 1 (k)
**Decyzja:**
- M1 = prolog + Q1 + scena „Welcome Home” po Q1.
- Losowych wrogów ustalamy z logu sesji testowej E1.
- SQ1 robimy później.

**Uzasadnienie:** Pierwsza sesja przy stole nie powinna się urywać zaraz po Q1, a pełna lista wrogów wynika dopiero z gry.

### D16 · 2026-10-31 · Kwestie z `{n}`: sklejanie fragmentów (h)
**Decyzja:**
- Tekst wokół luk i wartości luk (nazwy wrogów, bohaterów, liczby, wstawiane teksty innych kluczy) generujemy jako osobne fragmenty.
- Companion skleja je w chwili odtwarzania.

**Uzasadnienie:**
- Zawsze działa natychmiast i bez eksplozji wariantów.
- Wybrane świadomie mimo słyszalnych szwów na łączeniach.

### D17 · 2026-10-31 · Sloty `VARIABLE_HERO` (i)
**Decyzja:** Na razie kwestie slotów `VARIABLE_HERO1–4` czytamy głosem narratora. Później dodamy wersje w głosie każdego bohatera, a plugin wybierze tę właściwą.
**Uzasadnienie:**
- W M1 takich kwestii nie ma (w całej grze jest ich 261).
- Gra podstawia bohatera N-tego gracza (`ActivePlayers[N]`), więc pełna obsługa wymaga wariantu na bohatera.

### D18 · 2026-10-31 · Narrator i Galaden (d)
**Decyzja:** Zostawiamy bez zmian.
**Uzasadnienie:**
- Referencja Galadena pochodzi z oryginalnych nagrań gry (`Galaden_QuestWon_1`, `Galaden_QuestSelect_2`, `Galaden_QuestLost_2`), a narratora z przerywnika `3_Wings Of War`.
- Podobieństwo 0,96 wynika z samego dubbingu, a nie z naszego wyboru.

### D19 · 2026-10-31 · Złoczyńcy (l)
**Decyzja:**
- Ne’Krula klonujemy już w M1.
- Pozostałych złoczyńców robimy przy ich misjach. Przy słabym klonie z krótkiej referencji (2,8–11,1 s) dostają gotowy głos o podobnym charakterze.

**Uzasadnienie:** W M1 mówi tylko Ne’Krul.

### D20 · 2026-10-31 · Okna wyboru (f)
**Decyzja:**
- Po otwarciu okna wyboru czytamy jego treść według kategorii, na start głosem systemowym. Samych opcji nie czytamy.
- Po kliknięciu czytamy wybraną odpowiedź:
  - część cytowaną (po myślniku lub w cudzysłowie) głosem bohatera, np. „Jestem wojowniczką” głosem Brynn;
  - opis (np. „deklaruje Brynn”) i opcje bez cytatu głosem narratora.

**Uzasadnienie:** Gracze widzą opcje na ekranie. Wybrana odpowiedź brzmi jak w słuchowisku, a przed wyborem nie ma długiego wyliczania.

### D21 · 2026-10-31 · Przełączniki kategorii (g)
**Decyzja:** Companion ma przełączniki kategorii: narracja, dialogi, komunikaty questu, walka i teren, UI i samouczek, okna wyboru, nagrody. Domyślnie wszystkie są włączone.
**Uzasadnienie:** Zgodnie z D02 lektor czyta wszystko, ale przy stole może się okazać, że część komunikatów męczy.

### D22 · 2026-10-31 · Gotowe głosy NPC (m)
**Decyzja:**
- Referencje bierzemy wyłącznie z nagrań z wyraźną zgodą lub licencją na syntezę (np. polskie zbiory mowy CC0/CC-BY, w których mówcy zgodzili się na takie użycie).
- Do tego mieszamy embeddingi kilku mówców w nowe, nieidentyfikowalne głosy.
- Konkretne głosy wybieramy odsłuchem przed E7. Dotyczy też docelowego głosu systemowego.

**Uzasadnienie:** Nie klonujemy głosów osób bez ich zgody. Mieszanie daje wiele różnych NPC z małej liczby źródeł.

**Zmiana 2026-11-01:** zastąpione przez D41 (projekt głosu dla każdej postaci, bez zbiorów mowy).

### D23 · 2026-10-31 · Muzyka pod lektorem (p)
**Decyzja:**
- W M1 nie wyciszamy muzyki; ustawiacie jej głośność w opcjach gry.
- Później dodamy przyciszanie przez Wwise: plugin zmienia głośność szyny muzyki.

**Uzasadnienie:** Rozwiązanie w Wwise działa tak samo na Windows i Macu, ale nie jest potrzebne do pierwszego testu.

### D24 · 2026-10-31 · Porządki w `analysis/REPORT.md` (v, w)
**Decyzja:**
- Cytaty z gry zastępujemy kluczami i opisem.
- Szacunki długości audio poprawiamy według tempa z `VOICES.md` i `BENCH.md`: lektor 9–10 znaków/s z pauzami, synteza 12,5–13,4.

**Uzasadnienie:** Repozytorium ma być wolne od treści gry, a stare liczby zakładały 15 znaków/s.

### D25 · 2026-10-31 · Mac: oryginał + BepInEx (s)
**Decyzja:**
- Na Macu BepInEx (z Doorstop) instalujemy w oryginalnym pakiecie w folderze Steam.
- Plik wykonywalny przepodpisujemy lokalnie (ad-hoc, wbudowane `codesign`) z uprawnieniem do zmiennych `DYLD_*`.
- Gra startuje ze Steam z opcją uruchamiania `"…/run_bepinex.sh" %command%`.
- Skrypt instalacji i cofania uruchamiamy ponownie po każdej aktualizacji gry.
- Terminal potrzebuje zgody „Zarządzanie aplikacjami”.
- Wymagana jest zgoda właściciela Maca.

**Uzasadnienie:** Zwykły start ze Steam bez dodatkowej kopii 3 GB. Koszt: ponowne uruchomienie skryptu po aktualizacjach.

### D26 · 2026-10-31 · Mac: companion na Pythonie z Homebrew (t)
**Decyzja:**
- Na Macu znajomego instalujemy Homebrew i Pythona (`brew install python`), a companion działa we własnym środowisku w folderze projektu.
- Instrukcja instalacji i odinstalowania jest częścią E6.

**Uzasadnienie:** Standardowe narzędzia, łatwe aktualizacje zależności. Koszt: Homebrew, Command Line Tools i Python zostają w systemie znajomego.

### D27 · 2026-10-31 · Porównanie modeli TTS przed generowaniem
**Decyzja:**
- Przed generowaniem M1 robimy porównanie (bake-off) na tych samych fragmentach tekstu. Kandydaci:
  - Chatterbox v2 dostrojony (fp32, referencje emocjonalne, parametry do kwestii, kilka podejść i wybór przez ASR);
  - Chatterbox v3 (nowsze wagi `t3_mtl23ls_v3`, `s3gen_v3`);
  - XTTS-v2;
  - OmniVoice, po sprawdzeniu polskiego i licencji wag.
- Ocena jest jawna: pliki podpisane nazwą modelu, odsłuch obok siebie.

**Uzasadnienie:**
- Odsłuch próbek z benchmarku: jakość „dostateczna”.
- Problemy:
  - wspólne dla wariantów: angielskie nazwy (np. „Frostgate”) są spolszczane, a odczyt jest jednolity, bez zmian tempa i barwy w dialogach;
  - fp32 brzmi wstępnie lepiej od fp16.

### D28 · 2026-10-31 · Reżyseria: adnotacja kwestii + referencje emocjonalne
**Decyzja:**
- Każda kwestia dostaje adnotację emocji i tempa (np. spokojnie, napięcie, okrzyk, szept) na podstawie treści i kontekstu.
- Emocja wybiera fragment polskiego dubbingu jako referencję oraz parametry syntezy.
- Zatwierdzasz słownik emocji i odsłuchujesz próbki.

**Uzasadnienie:** Same parametry kategorii nie dają zmian tempa i barwy w obrębie dialogu.

**Zmiana 2026-11-01:** po porównaniu modeli zastąpione przez D35 (neutralna referencja, adnotacja tylko kategorii i tempa).

### D29 · 2026-10-31 · XTTS-v2: akceptacja licencji CPML
**Decyzja:** Akceptujesz Coqui Public Model License dla wag XTTS-v2, więc XTTS bierze udział w porównaniu (D27).

**Uzasadnienie:** Projekt jest prywatny i niekomercyjny, a CPML dopuszcza taki użytek.

### D30 · 2026-10-31 · Aktywacje wrogów czytane głosem systemowym (y)
**Decyzja:**
- Lektor czyta tekst aktywacji wroga z `UIEnemyActivationDialog` (`ENEMY_ACTIVATION_*` i taktyki) głosem systemowym.
- Aktywacje mają osobny przełącznik kategorii (D21).
- Do zakresu M1 dochodzą aktywacje wrogów z losowania widzianych w E1: bandyty, fanatyka i fae.

**Uzasadnienie:** To instrukcja ruchu wroga, którą przy stole i tak ktoś czyta. Przełącznik pozwala wyłączyć ją, gdy się powtarza.

### D31 · 2026-10-31 · Cel misji czytany przy zmianie (x)
**Decyzja:**
- Lektor czyta nowy cel misji, gdy gra podmienia go w HUD.
- Czyta też zmiany samego licznika (np. 1/4 → 2/4).
- Głos systemowy, osobny przełącznik kategorii (D21).
- Źródło: `UIGame._lastObjectiveKey` i `_LastObjectiveArguments`.

**Uzasadnienie:** Cele są krótkie, a przy stole wszyscy od razu wiedzą, co dalej.

### D32 · 2026-10-31 · Nowe źródła tekstu w pluginie: E4, test w E5
**Decyzja:** Obserwację źródeł spoza okien wiadomości (aktywacja wroga, ewentualnie cel misji) dodajemy w E4 i sprawdzamy w sesji E5. Nie robimy dodatkowej sesji E1.

**Uzasadnienie:** Miejsca odczytu są znane z dekompilacji (`GameController` i `UIGame`), a osobna sesja tylko po to opóźniłaby E2.

### D33 · 2026-11-01 · Model TTS: OmniVoice, 32 kroki (a)
**Decyzja:**
- M1 generujemy OmniVoice (`k2-fsa/OmniVoice`): fp16, 32 kroki, domyślne CFG 2,0. *Zmiana 2026-11-01: fp32 z przyspieszeniami (D42).*
- Akceptujesz licencje wag do prywatnego użytku: model CC-BY-NC, tokenizer audio Boson Higgs Audio 2 Community License. Wag ani wygenerowanego audio nie rozpowszechniamy.
- Referencje dla OmniVoice tniemy na granicach słów (do 10 s), a transkrypcja pochodzi z tego samego wycinka.

**Uzasadnienie:**
- Najlepsze oceny w obu rundach odsłuchu (`analysis/BAKEOFF.md`), CER bliski zera i najwyższe podobieństwo głosu.
- 16 kroków skraca czas o połowę, ale brzmi gorzej i ma więcej błędów.
- Koszt: na GTX 1650 Ti ok. 30 h na jedno podejście M1.

**Zmiana 2026-11-07:** zakaz rozpowszechniania wygenerowanego audio zastąpiony przez D76 (publiczne wydania). Wag nadal nie rozpowszechniamy.

### D34 · 2026-11-01 · Tempo czytania (b)
**Decyzja:**
- Narracja w scenach fabularnych (kategoria `narracja_fabularna`, np. intro i outro misji): tempo naturalne, przejęte z referencji, pauza między zdaniami 0,35 s.
- Dialogi bohaterów oraz narrator i system w trakcie rozgrywki: tempo bazowe 1,2, rosnące z długością kwestii do 1,4. Wstępnie: 1,2 do 80 znaków, potem liniowo do 1,4 przy 300 znakach. Progi korygujemy po odsłuchu E3.
- Pauza między zdaniami poza scenami fabularnymi: 0,25 s.
- Gdy automat wykryje uciętą końcówkę, ponowne podejście dostaje niższe tempo.

**Uzasadnienie:** Szybsze tempo brzmiało lepiej, zwłaszcza w długich tekstach. Najszybsze tempo psuło krótkie kwestie, a krótki okrzyk przy 1,2 urwał się na końcu. Mocny akcent i naturalne tempo pasują do narratora w scenach między rozgrywkami.

### D35 · 2026-11-01 · Ekspresja: neutralna referencja (c, zmienia D28)
**Decyzja:**
- Jedna neutralna referencja na głos i domyślne CFG 2,0. Emocję model bierze z tekstu.
- Adnotacja kwestii w E2 obejmuje tylko kategorię i tempo (D34). Referencji emocjonalnych w M1 nie używamy.

**Uzasadnienie:** Referencje emocjonalne nie poprawiły ocen w żadnym modelu, a niższe CFG obniżyło ocenę emocji. Mniej pracy w E2.

### D36 · 2026-11-01 · Głos systemowy na M1: narrator (e)
**Decyzja:** Głos systemowy to narrator z neutralną referencją i tempem według D34. Docelowy osobny głos wybieramy w E7 (D22).

**Uzasadnienie:** Komunikaty systemowe czytane narratorem dostały w odsłuchu 4/4/4 i 4/4/5.

### D37 · 2026-11-01 · Nazwy własne: jak zapisane, z wyjątkami (u)
**Decyzja:**
- Angielskie nazwy zostają w tekście tak, jak są zapisane.
- Zapis fonetyczny w słowniku dostają tylko nazwy, które w E3 wyjdą źle (ASR i lista odsłuchu).
- Nie wklejamy nazw generowanych po angielsku.

**Uzasadnienie:** OmniVoice czytał nazwy w zwykłym tekście dobrze. Wklejanie po angielsku wypadło źle we wszystkich modelach, a zapis fonetyczny dał błąd wymowy.

### D38 · 2026-11-01 · Podejścia i odsłuch w E3
**Decyzja:**
- Kwestie bohaterów: 3 podejścia. Pozostałe: 1 podejście i ponowne, gdy automat odrzuci wynik.
- Automat (ASR: CER i ucięta końcówka, podobieństwo głosu, długość) wybiera najlepsze podejście.
- Przed E5 odsłuchujesz kwestie odrzucone po ponownym podejściu i losowe 5% reszty (ok. 10 min).

**Uzasadnienie:** Kwestie bohaterów to 7% znaków M1, a automat nie wykrywa zmiany głosu w trakcie kwestii (F01 w rundzie 2). M1 to ok. 35–38 h pracy GPU.

### D39 · 2026-11-01 · Koszt całej gry: decyzja po E3
**Decyzja:** M1 generujemy OmniVoice. O modelu dla całej gry decydujemy po E3, przed E7, na podstawie czasu zmierzonego po przyspieszeniach i uwag z odsłuchu. Opcje to OmniVoice dla całej gry albo hybryda (np. szybszy model dla komunikatów, reguł i UI).

**Uzasadnienie:** Cała gra (D02, ok. 1,43 mln znaków) to na tej karcie ok. 610 h pracy GPU na jedno podejście, czyli ok. 25 dób. Przyspieszenia z E3 mogą to istotnie zmienić.

### D40 · 2026-11-01 · Crash przy wyjściu: diagnoza w E4 (z)
**Decyzja:**
- W E4 plugin dostaje odpinanie subskrypcji przy wyjściu z gry.
- Przed sesją E5 robisz dwa krótkie testy wyjścia (start, menu, wyjście): z samym BepInEx i z pluginem.

**Uzasadnienie:** Bez moda gra zamyka się czysto, więc przyczyną jest loader albo plugin. Crash występuje tylko przy wyjściu, a zapisy gry są kompletne, więc nie blokuje E2 i E3.

### D41 · 2026-11-01 · Głosy postaci NPC: projekt głosu
**Decyzja:**
- Każda postać w grze dostaje własny głos. Postacie bez głosu z dubbingu (D06) dostają głos zaprojektowany w OmniVoice, bez klonowania nagrań osób.
- Projekt zaczyna się od portretu postaci z plików gry (`d3/storymessagecharacters`, tekstura `*_Dialogue`) i opisu charakteru. Z nich wynika opis głosu (płeć, wiek, wysokość), własne zdanie referencji w stylu postaci (nie tekst gry) i tempo referencji.
- Do QA trafiają 4 kandydaci na postać, wybrani z większej puli tak, żeby różnili się barwą. Odpadają kandydaci z błędami ASR i z wysokością głosu spoza płci postaci.
- Wybrany kandydat zostaje stałą referencją postaci. Wybory zapisujemy w [CASTING.md](CASTING.md).
- W M1 projektujemy Adelynn i Ronana („Welcome Home”). Pozostałe postacie projektujemy po rozegraniu M1 z lektorem.
- Kwestie NPC mają tempo dialogów z D34, jak bohaterowie.
- Obsada M1 (runda 2): Adelynn: starsza kobieta, niski głos; Ronan: starszy mężczyzna, bardzo niski głos (szczegóły w CASTING.md).

**Uzasadnienie:**
- Projekt głosu nie wymaga pobierania danych ani zgody mówców, a każdą postać da się dopasować do wyglądu.
- Pierwsza runda bez portretu i z neutralnym tekstem dała głosy niepasujące do postaci.

### D42 · 2026-11-01 · OmniVoice w fp32 z przyspieszeniami (E3)
**Decyzja:**
- OmniVoice liczymy w fp32 zamiast fp16 (zmiana D33). Kroki i CFG bez zmian.
- Tokenizer audio po zakodowaniu referencji przenosimy na CPU, żeby model w fp32 mieścił się w 4 GB VRAM.
- Gałąź bez warunku (CFG) liczymy osobno, bez dopełniania do długości gałęzi z warunkiem (`lektor.synth`).
- Zmiana typu zmienia identyfikator modelu w kluczu cache: `omnivoice-08be0b4-fp32-s32-cfg2.0`.

**Uzasadnienie:**
- GTX 1650 Ti nie ma rdzeni tensorowych: mnożenie macierzy w fp16 osiąga 0,38 TFLOPS, w fp32 2,1 TFLOPS.
- Sam fp32 z tokenizerem na GPU spadał do pamięci systemowej (173 s na zdanie); po przeniesieniu tokenizera: 23 s; bez dopełniania: 17 s (tokeny identyczne w 100%).
- Próbka 11 fragmentów M1 (8 głosów, 19–230 znaków, te same ziarna): CER średnio 0,007 w obu ustawieniach, podobieństwo barwy 0,931 wobec 0,933, tempo identyczne. Czas 0,142 s na znak wobec 1,075 s (7,6× szybciej), szczyt VRAM 2,5 GB.
- Koszt wywołania: ok. 7,8 s stałe + 0,085 s na znak. M1 z podejściami bohaterów to ok. 5 h zamiast ok. 39 h.
- Odsłuch próbki w obu wersjach (2026-11-01): bez istotnej różnicy. Szybszy wariant obowiązuje też w kolejnych generowaniach.

### D43 · 2026-11-02 · Odsłuch E3: M1 bez poprawek, końcówki pod kontrolą w kolejnych generowaniach
**Decyzja:**
- Audio M1 przyjmujemy bez poprawek. Uwagi z odsłuchu zostają na kolejne generowania.
- W każdym kolejnym generowaniu pilnujemy uciętych końcówek wypowiedzi i je poprawiamy. Automat sprawdza też krótkie ostatnie słowo i urwanie mowy przy końcu pliku. Fragment z uciętą końcówką generujemy ponownie wolniej.
- Kandydaci do słownika wymowy (D37) przy następnym generowaniu:
  - imię Kehli czytane jako „Keli”;
  - wyraz z „rz” wymówiony z przeciągniętym „r”.
- Głos Ne’Krul (`nekrul`) w tempie dialogów brzmi za wolno. Tempo sprawdzamy przy następnym generowaniu jego kwestii.

**Uzasadnienie:**
- Ocena ogólna bardzo dobra: 54 z 61 fragmentów na liście bez uwag.
- Uwagi do 7 fragmentów:
  - 2 ucięte końcówki, obie w losowej próbce i niewykryte przez automat (zgubione końcowe „i” i urwane zakończenie);
  - 2 błędy wymowy;
  - 1 za wolne tempo;
  - 1 za słaba intonacja wykrzyknika;
  - 1 błąd w tekście gry, który głos przeczytał poprawnie.
- Imiona, które ASR zapisuje inaczej („Fuks”, „Vaerix”), brzmią dobrze.

### D44 · 2026-11-02 · Treść bez nagrania w E4: pominięcie i log
**Decyzja:**
- Companion pomija wartość luki albo kwestię bez nagrania i czyta resztę kwestii, a log zbiera braki. Dotyczy to np. łupu (`RawText`) i kluczy znanych dopiero w grze.
- Syntezę na żywo dodajemy po pomiarze na MacBooku M5 (E6).

**Uzasadnienie:** Na GTX 1650 Ti OmniVoice ma RTF ok. 2,4. Pięć sekund łupu to ok. 12 s czekania, czyli ponad limit 2–3 s z D03.

### D45 · 2026-11-02 · Kolejność: okno przerywa, cel i aktywacja czekają
**Decyzja:**
- Nowe okno przerywa audio poprzedniego okna (D03).
- Cel misji (D31) i aktywacja wroga (D30) czekają w kolejce, aż skończy się bieżąca kwestia.

**Uzasadnienie:** Cel i aktywacja zwykle pojawiają się razem z oknem questu i nie powinny go ucinać.

### D46 · 2026-11-02 · Start companiona: skrypt przed grą
**Decyzja:**
- W E4 i E5 companion uruchamiasz skryptem przed grą.
- Plugin sam łączy się z companionem i ponawia połączenie.
- Autostart przez plugin rozważamy w E6.

**Uzasadnienie:** Prostsze i bez uruchamiania zewnętrznego programu z gry, co nie miesza się z diagnozą crasha przy wyjściu (D40).

### D47 · 2026-11-02 · Odtwarzanie: sounddevice
**Decyzja:** Companion odtwarza audio przez pakiet `sounddevice` (PortAudio), zainstalowany tylko w środowisku projektu.
**Uzasadnienie:** Ta sama ścieżka na Windows i macOS. Pozwala zatrzymać dźwięk w kilkadziesiąt ms (D13: przerwanie poniżej 0,3 s).

### D48 · 2026-11-02 · Szczegóły odtwarzania w companionie (doprecyzowanie D03, D20, D45)
**Decyzja:**
- Odpowiedź bohatera po wyborze opcji (D20) gra do końca. Okno otwarte w jej trakcie czeka i gra od początku po niej.
- Kolejka (cel, aktywacja) rusza po 0,35 s bez zdarzeń okien. Zamknięcie okna i otwarcie następnego przychodzą razem, więc cel nie wcina się między okna.
- Cel lub aktywacja przerwane przez nowe okno wracają raz na początek kolejki.
- Zamknięta aktywacja wypada z kolejki. Nowszy cel zastępuje starszy.
- Cel odczytany w ciągu 30 s jako wartość luki w oknie (okno questu z kluczem celu w `{n}`) nie gra drugi raz.
- Okno z wyłączoną kategorią (D21) nie gra, ale zatrzymuje audio poprzedniego okna, bo tamto zniknęło z ekranu.
- Pokrycie liczymy dla okien z lektorem, bez przerywników z dubbingiem gry (D14). Okna złożone tylko z treści znanej dopiero w grze (łup) liczymy osobno (D44).

**Uzasadnienie:** Bez tego odpowiedź z wyboru byłaby od razu ucinana przez następne okno, a cel czytany dwa razy albo w pół okna. Te reguły nie zmieniają zakresu ani obsady, tylko doprecyzowują kolejność.

### D49 · 2026-11-02 · Braki bazy M1: pominięte; w kolejnych misjach nagrania wszystkich kwestii
**Decyzja:**
- W M1 companion pomija i loguje (D44) klucze, których nie ma w bazie E2:
  - `TRAVEL_57` i `DEFAULT_GET_TREASURE_MULTI` z sesji E1;
  - do 87 kluczy zakresu M1, które gra wstawia w węzłach łupu i testów.
- Od kolejnych scenariuszy (E7) baza obejmuje nagrania wszystkich kwestii. Inwentarz E2 czyta też parametry węzłów łupu i testów, a nie tylko przypisania w grafach (`SetStringKey`).

**Uzasadnienie:** M1 jest poziomem testowym. Inwentarz poprawiamy raz, przed kolejnymi misjami (E4_COMPANION.md).

### D50 · 2026-11-02 · Kryterium pokrycia E4 bez okien samego łupu
**Decyzja:** Do kryterium „audio dla ≥ 98% okien” nie wliczamy okien, których cała treść to lista łupu składana przez grę. Wynik E4: 332 z 337 okien (98,5%).
**Uzasadnienie:** Zgodnie z D44 companion w E4 nie czyta treści znanej dopiero w grze.

### D51 · 2026-11-02 · Łup składany z fragmentów
**Decyzja:**
- Listę łupu (`RawText`: nagłówek, potem nazwy przedmiotów albo kart z liczbami) companion czyta z pregenerowanych fragmentów: nagłówków i nazw z puli łupu misji.
- Listę rozpoznaje po tekście.
- Wprowadzamy to razem z pełnym inwentarzem (D49), w E7. Synteza na żywo zostaje zapasem po pomiarze na M5 (D44).

**Uzasadnienie:** Działa bez GPU przy stole i na Macu, a pula nazw w misji jest skończona.

### D52 · 2026-11-02 · Bazowy Python `.venv` w folderze projektu
**Decyzja:** Bazowy CPython 3.12.13 dla `.venv` (z uv, D12) leży w `analysis/work/python/` (ignorowane w Git). `home` w `.venv/pyvenv.cfg` wskazuje tę kopię. Skrypt `lektor-companion.ps1` sprawdza ją przed startem.
**Uzasadnienie:**
- Aplikacja Claude jest pakietem MSIX, więc Python zainstalowany z niej do `%LOCALAPPDATA%\LektorPL\python` trafił do prywatnego folderu pakietu.
- Poza aplikacją `.venv` go nie widział: w teście B wystąpił błąd „No Python at …”.
- Folder projektu na D: nie jest wirtualizowany.

### D53 · 2026-11-02 · Crash przy wyjściu: test C z etapami pluginu przed E5
**Decyzja:** Przed sesją E5 robimy test C ([E4_EXIT_TEST.md](E4_EXIT_TEST.md)): plugin 0.2.1 z `Diagnostics.Stage` od 0 do 3, do pierwszego crasha. Poprawka trafi do pluginu na sesję E5.
**Uzasadnienie:**
- Test A (sam BepInEx) przeszedł bez crasha, a test B (plugin 0.2.0) skończył się crashem w `mono_domain_free`.
- Przy stole na Macu okno crasha przy każdym wyjściu byłoby uciążliwe, a przyczyna może dotyczyć też Maca.

### D54 · 2026-11-02 · Crash przy wyjściu: poprawka MonoMod (test D)
**Decyzja:**
- Test D: `BepInEx\core\MonoMod.Utils.dll` zamieniamy na kopię bez zapisu flagi `corlib_internal`.
  - Kopię tworzy `monomod-fix.ps1`, a podmienia `lektor-hook.ps1 -MonoModFix`.
  - Plugin od razu na etapie 4, z companionem.
- Jeśli crash zniknie, `-Install` nakłada poprawkę domyślnie i sprawdza sumy SHA-256 (oryginału i kopii).
- Jeśli nie zniknie, akceptujemy crash przy wyjściu i przechodzimy do sesji E5.

**Uzasadnienie:**
- Test C: crash wystąpił już na etapie 0, gdy plugin jest wczytany, ale nic nie robi. Kod pluginu nie ma więc wpływu.
- MonoMod.Utils 22.1.29.1 z BepInEx 5.4.23.5 liczy położenie flagi w strukturze `MonoAssembly` bez pola `ignores_checks_assembly_names`, które ma Mono z Unity 2022.3.
  - Na x86 bajt trafia w ten wskaźnik (+0x4F zamiast +0x53).
  - Przy wyjściu `mono_domain_free` zwalnia uszkodzoną listę. To MonoMod #329, naprawione w MonoMod 25.
- HarmonyX robi ten zapis przy każdym patchu (proxy `ILGenerator`), a BepInEx patchuje `Assembly.LoadFile` także bez pluginów.
  - Nie wiemy na pewno, dlaczego test A przeszedł.
  - Zły wskaźnik ma stałą wartość 0x01000000, więc skutek jego zwolnienia zależy od tego, co leży pod tym adresem.
- Kopia różni się od oryginału jedną instrukcją: `stind.i1` zamieniam na dwa `pop`.
  - Flaga i tak nie trafiała w swoje pole, więc Harmony działa jak dotąd.
  - Porównanie wszystkich metod potwierdza, że zmieniła się tylko ta jedna.
- `HarmonyBackend = dynamicmethod` nic by nie zmienił. `mscorlib` gry ma `DynamicMethod.il_info`, więc MonoMod już domyślnie używa tego generatora.
- Ten sam wzór pomija pole także na x64, więc sprawdzimy to na Macu w E6.

**Wynik (2026-11-02):** test D bez crasha: plugin na etapie 4, połączenie z companionem, w `Crashes` brak nowego folderu. Od teraz `-Install` nakłada poprawkę domyślnie. Wyjście po 30-minutowej sesji E5 też było bez crasha.

### D55 · 2026-11-02 · Uwagi z sesji E5: M1 bez poprawek, zmiany w kolejnych scenariuszach
**Decyzja:** Audio i plugin M1 zostają bez zmian. Uwagi z sesji uwzględniamy w kolejnych generowanych scenariuszach (E7):
1. **Aktualizacje celu z licznikiem** (klucze do bramy X/4, mieszkańcy X/2; `Q1_OBJECTIVE_5`, `Q1_OBJECTIVE_6`) powtarzały się przy każdej zmianie licznika.
   - Licznik nie miał nagrania (luka `VariableInt` w celu), więc brzmiał sam tekst.
   - Sposób odczytu (za każdym razem, tylko licznik, tylko pierwszy raz) ustalimy w QA przed E7.
2. **Łup i zdobyte przedmioty** czyta narrator. To wykonanie D49 i D51 (nagrania wszystkich kwestii, łup z fragmentów).
3. **Kehli:** modulacja głosu zmienia się między kwestiami dialogów. Barwę i wysokość ujednolicamy przez referencję i wybór podejść.
4. **Ronan i Baronessa Adelynn:** głosy nie do końca pasują. Przed scenariuszem, w którym mówią, robimy ponowny dobór według D41.
5. **Opis misji przy wyborze na mapie** czyta narrator. To nowe źródło tekstu w pluginie: plugin go teraz nie widzi, a w dzienniku ze sceny mapy nie ma takich zdarzeń. Do tego nagrania opisów misji.

**Uzasadnienie:** Prośba użytkownika po sesji E5: nie poprawiać teraz, uwzględnić przy kolejnych scenariuszach.

### D56 · 2026-11-02 · E5 zamknięte
**Decyzja:** E5 uznajemy za zamknięte. Okna łupu wielokrotnego (`DEFAULT_GET_TREASURE_MULTI`) liczymy w kryterium tak jak łup pojedynczy w D50. Pokrycie wynosi wtedy 99,6%. Plugin zostaje zainstalowany w grze na Windows.
**Uzasadnienie:**
- Opóźnienia spełniają D13 z zapasem.
- Wszystkie braki to klucze, które M1 świadomie pomija (D49). Od E7 i tak je nagrywamy (D49, D51).

### D57 · 2026-11-02 · Zakres E6: instalacja na Windows i Macu z instrukcją
**Decyzja:**
- E6 przygotowuje instalację na Macu i na Windows. Ręczne uruchamianie skryptów zastępuje folder `Descent-Lektor-PL` z plikami do dwukliku.
- Instrukcja `docs/INSTRUKCJA.md` dla użytkownika (kopia w paczce) opisuje instalację, ustawienia, uruchamianie, wyłączanie i odinstalowanie.
- Pomiar syntezy na żywo na M5 (MLX/MPS) przenosimy do E8.

**Uzasadnienie:**
- Prośba użytkownika.
- Nazwa folderu ma mówić, do jakiej gry jest dodatek.
- Lektor używa pregenerowanego audio, a pomiar wymagałby na Macu znajomego dużych bibliotek.

### D58 · 2026-11-02 · Loader: Doorstop i własny punkt wejścia (zmienia D11 i D25 w części loadera)
**Decyzja:**
- Na obu systemach Doorstop 4.6 wczytuje nasz `LektorPL.Loader.dll` z folderu paczki, bez BepInEx, Harmony i MonoMod.
- Loader czeka, aż gra wczyta `UnityEngine.CoreModule`, a przy pierwszej scenie uruchamia Core.
- BepInEx z poprawką D54 zostaje w repozytorium jako zapas deweloperski.

**Uzasadnienie:**
- Doorstop od 4.5 działa natywnie na arm64.
- BepInEx 5 (MonoMod 22) na Macu ruszyłby tylko pod Rosettą, która znika po macOS 27.
- Na Windows znika poprawiony plik MonoMod. W folderze gry zostają 3 pliki Doorstop.
- Rdzeń od początku nie zależy od loadera (D11).

**Wynik testu W1 (2026-11-04, Windows):**
- Loader wykrył `UnityEngine.CoreModule` przez `AssemblyLoad`, a rdzeń wystartował na pierwszej scenie (`Splash`), ok. 11 s po starcie Doorstop.
- Gra startowała i działała normalnie. Wyjście było bez crasha, bez BepInEx i bez poprawki D54.

### D59 · 2026-11-02 · Companion uruchamia plugin (zmienia D46)
**Decyzja:**
- Gdy port companiona jest wolny, plugin uruchamia go w tle z Pythona w paczce.
- Companion kończy się po zamknięciu gry (sprawdza proces gry i rozłączenie).
- Pliki „Wyłącz lektora” i „Włącz lektora” wyłączają cały dodatek bez odinstalowania. „Odinstaluj” usuwa pliki z folderu gry.

**Uzasadnienie:**
- Gra startuje zwykłym przyciskiem w Steam.
- Powód D46, czyli diagnoza crasha przy wyjściu, odpadł (D54).
- Użytkownik chce łatwego wyłączenia i odinstalowania.

**Wynik testu W1 (2026-11-04, Windows):**
- Plugin uruchomił companion (0,44 s na wątku gry, w czasie ekranu startowego), a połączenie było po 0,56 s.
- Lektor czytał od pierwszego okna: 17 okien, pokrycie 100%, start p95 0,17 s, przerwanie p95 0,13 s.
- Companion skończył się 1,1 s po wyjściu z gry (powód `gra_zamknieta`).

**Wynik testu W2 (2026-11-04, Windows, paczka z zipa na Pulpicie, według `INSTRUKCJA.md`):**
- Każdy krok zadziałał, a instrukcja była jasna.
- W obu sesjach z lektorem plugin uruchomił companion, a ten zamknął się ok. 1 s po wyjściu z gry. Wszystkie okna miały audio, start p95 0,13 s.
- Sesja po „Wyłącz lektora” nie zostawiła dziennika loadera: Doorstop nie wczytał dodatku.
- Po „Odinstaluj” folder gry był jak przed instalacją.

### D60 · 2026-11-02 · Python w folderze paczki, paczka kompletna (zmienia D26)
**Decyzja:**
- Companion działa na Pythonie 3.12 z python-build-standalone, czyli tych samych buildach, które instaluje uv. Python leży w folderze paczki razem z `numpy`, `sounddevice` i `soundfile`.
- Biblioteki instaluję przy budowie paczki, a pobrania mają przypięte sumy SHA-256.
- Instalacja nie potrzebuje internetu, hasła administratora, Homebrew ani Command Line Tools.
- Na Macu nie instaluję samego uv, bo paczka ma gotowe środowisko.

**Uzasadnienie:**
- Użytkownik wybrał opcję „wszystko w folderze” i paczkę kompletną.
- Na Macu znajomego nic nie zostaje poza folderem: odinstalowanie to usunięcie folderu.
- uv byłby tylko pośrednikiem, który pobiera ten sam Python.

### D61 · 2026-11-04 · Sesja na Macu później, E7 startuje wcześniej
**Decyzja:**
- Sesja E6 na Macu odbędzie się później. Do tego czasu E6 zostaje otwarte tylko w tym kroku: paczka Mac jest gotowa i sprawdzona na atrapach.
- E7 zaczynamy bez czekania na sesję na Macu.

**Uzasadnienie:** Użytkownik nie ma teraz dostępu do Maca.

### D62 · 2026-11-04 · Kampania znajomego w slocie 5, z niej zakres E7
**Decyzja:**
- Zapisy znajomego z Maca (jeden slot, 23,3 h, wersja gry 2.0.10) skopiowałem do nowego slotu `SavedGames\5` w folderze gry. Sloty 1–4 zostały bez zmian. Kopia robocza leży w `analysis/work/saves/mac-friend`.
- Zakres E7 wyznacza ta kampania. Stan odczytuje `analysis/tools/campaign_state.py` (identyfikatory na konsolę, tytuły PL w `analysis/work/out/campaign_state.md`).
  - Rozegrane: Q1, Q3, Q4 (`STORY_QUEST_4_S`), Q2, Q5, SQ1 oraz wydarzenia E3B, E4B, E4A i miejskie `CITY_EVENT_0`, `CITY_EVENT_4`, `CITY_EVENT_1`.
  - Dostępne na mapie: scenariusze Q6, Q7, Q8 i wydarzenia E5B, EC3, EC1.

**Uzasadnienie:**
- Zapis to JSON. Gra wybiera najnowszy plik po nazwie i nie sprawdza wersji ani platformy przy wczytaniu (`SaveLoadController`).
  - Pole `AssetBundleVersion` różni się między Makiem (3) i Windows (2), ale gra go nie porównuje.
  - Nowy slot niczego nie nadpisuje. Wycofanie to usunięcie folderu `5`.
- Synchronizacja z chmurą Asmodee działa tylko po zalogowaniu i rozpoznaje sloty po `SlotGUID`, więc slot znajomego nie koliduje z Twoimi.
- Użytkownik chce nagrywać to, co grupa może teraz wybrać, a nie kolejny scenariusz po Q1.

### D63 · 2026-11-04 · Zakres i kolejność E7
**Decyzja:** E7 obejmuje wszystko, co jest dostępne na mapie (D62), z uwagami z E5 (D55). Kolejność:
1. Przygotowanie:
   - postacie poboczne z Q6–Q8 i wydarzeń oraz ich głosy (D41, QA z próbkami);
   - ponowny dobór Ronana i Adelynn oraz ujednolicenie Kehli (D55);
   - pozostałe czynności przygotowawcze.
2. Test: pierwsze wydarzenie poboczne w całym cyklu (baza, audio, plugin, gra).
3. Jeden duży blok autonomiczny: pozostałe scenariusze i wydarzenia oraz zaktualizowane paczki instalacyjne na Windows i Maca.

**Uzasadnienie:** Wybór użytkownika w QA. Test na jednym wydarzeniu sprawdza cały cykl na małym zakresie, zanim ruszy duży blok.

### D64 · 2026-11-04 · Odczyt celu z licznikiem i guzików ogólnych
**Decyzja:**
- Cel z licznikiem (D55 pkt 1): pierwszy raz lektor czyta cały tekst celu, a przy kolejnych zmianach sam licznik (np. „dwa z czterech”). Potrzebne są nagrania liczebników.
- Okna z wyborem: lektor czyta wybrany guzik (D20), ale pomija guziki ogólne typu „Kontynuuj”. Przykładem jest pytanie o koniec rundy mroku (ruch wrogów). Treść okna czyta jak zawsze.

**Uzasadnienie:** Wybór użytkownika w QA i uwaga z gry. Powtarzany cały cel i odczyt „Kontynuuj” nic nie wnoszą.

### D65 · 2026-11-04 · Model w E7: OmniVoice (część D39)
**Decyzja:** Scenariusze E7 generujemy OmniVoice, jak M1. O modelu dla całej gry (D39) decydujemy przy większym zakresie.

**Uzasadnienie:**
- Nowy tekst Q6–Q8 to ok. 89 tys. znaków, tyle co M1 (ok. 6–7 h GPU przy 0,235 s na znak z E3).
- Głosy i jakość zostają takie jak w M1.

### D66 · 2026-11-04 · E7: podróże i miasto w zakresie, test na E5B, odbiór na Macu
**Decyzja:**
- Zakres E7 (D63) obejmuje też wydarzenia podróży aktu 1 (ok. 32 tys. znaków, narrator) i teksty budynków w mieście (ok. 9 tys. znaków). Razem E7 to ok. 140 tys. znaków, czyli ok. 9–10 h GPU.
- Test cyklu: wydarzenie E5B „Cena wiedzy” (Astarra i Syrus). Grasz je sam na Windows ze slotu 5.
- Odbiór dużego bloku to gra ze znajomymi na Macu. Paczka Windows też musi być kompletna, ale bez osobnego testu odbioru.

**Uzasadnienie:**
- Podróże i miasto wypadają przy każdym wyjściu na Q6–Q8. Bez nich lektor milczałby w części gry.
- E5B jest najkrótsze i sprawdza jednocześnie nowy głos NPC i głos bohatera z dubbingu.
- Wybór użytkownika w QA.

### D67 · 2026-11-04 · E7: obsada, runda 1
**Decyzja:**
- Astarra dostaje głos kandydata `adelynn_d3_s5` (projekt: starsza kobieta, średnia wysokość).
- Adelynn zostaje przy obecnym głosie, więc jej kwestie z M1 nie powstają od nowa.
- Kehli dostaje referencję `kehli_srodek`. Jej kwestie z M1 powstaną od nowa.
- Ronan: żaden kandydat nie przeszedł. Ma być niski i urywany, z chrypą jak u wikinga, więc powstają nowe warianty (runda 1b).
- W każdym zestawieniu kandydatów strona odsłuchu pokazuje też głosy już wybrane.

**Uzasadnienie:** Wybór z odsłuchu. Liczby (F0, rozrzut) były tylko podpowiedzią. Sekcja z wybranymi głosami pozwala sprawdzić, czy rodzaj głosu się nie powtarza.

### D68 · 2026-11-05 · E7: obsada, rundy 1b, 2 i 3
**Decyzja:**
- Ronan: `ronan_d1_s29`, bez dodatkowej chrypy. Referencja ma urywane frazy. Ronan dostaje 3 podejścia na fragment, bo taka referencja czasem daje powtórzenie.
- Kathryn: `kathryn_d3_s29`. Poruczniczka Rand: `ltrand_d3_s29`. Mistrz Bruli: `bruli_d2_s29`.
- Herbie: `herbie_d4_s5`. Szaman Mok: `mok_d3_s5`. Książę Banita: `outlaw_d2_s17`.
- Xenith: klon z dubbingu (jak D19).
- Automat dostaje regułę pauzy (ponad 1,2 s w środku kwestii), a fragment z wadą ma do 3 ponownych podejść zamiast jednego.

**Uzasadnienie:** Wybór z odsłuchu. W pierwszej kwestii Ronana użytkownik usłyszał za długą pauzę i powtórzenie, a ASR dał tam CER 0,064, poniżej progu 0,08. Kolejne podejścia wyszły z CER 0. W teście E5B jedno ponowne podejście zostawiło ucięte końcówki u Astarry.

### D69 · 2026-11-05 · E7: odblokowania po Q6–Q8
**Decyzja:**
- Do M2 dochodzą wydarzenia otwierane przez Q6–Q8 (E6A, E7A, E8A) i wydarzenia warunkowe z mapy (E8B, EC2, EC4, SQ1A, E5A).
- Scena przed Q9 wchodzi jako zabezpieczenie. Z danych gry nie wynika, czy odpala się sama po Q6–Q8.
- Q9 i SQ2 nie wchodzą. Oba to pełne scenariusze wybierane na mapie, SQ2 ma ok. 47 000 znaków.
- Nowe postacie: Mistrz Flint (`flint_d2_s17`), Mistrz Galgoraz (`galgoraz_d1_s53_drzenie`, z osobnej rundy: głos bardzo starej osoby, z drżeniem w referencji).

**Uzasadnienie:** Lektor nie powinien milknąć zaraz po ukończeniu scenariuszy ani w wydarzeniach, które mogą wypaść przy stole. Scenariuszy, które trzeba dopiero wybrać na mapie, generujemy dopiero wtedy, gdy będą dostępne. Pierwszy szacunek SQ2 był błędny, więc decyzję podjęto po sprostowaniu.

### D70 · 2026-11-05 · E7: wyniki testu E5B
**Wynik testu w grze:** opis misji czytany poprawnie, głosy brzmią dobrze, „Kontynuuj” bez odczytu, gra działa płynnie. Trzy poprawki przed blokiem B.

**Decyzja:**
- Opis misji milknie po zamknięciu panelu celu. Plugin 0.4.1 sprawdza widoczność panelu, bo `CurrentNode` zostaje ustawiony po zamknięciu.
- Cytat w opcji wyboru w M2 czyta bohater, który mówi w oknie (rozszerza D20). Mówca NPC to rozmówca, więc jego cytat zostaje przy narratorze. Opcje bez cudzysłowu też zostają przy narratorze, bo wśród nich są opisy testów i odpowiedzi skierowane do mówcy.
- Fragmenty M2 mają imię zapisane fonetycznie: „Keli” zamiast „Kehli”. Okno gry i `text_norm` zostają bez zmian, a companion porównuje tekst luki po tej samej zamianie. M1 się nie zmienia.
- Kampania znajomego wróciła do slotu 5 po teście (8 z 8 plików identycznych). Stan po teście leży w `analysis/work/saves/slot5-po-e5b`.

**Uzasadnienie:** To uwagi użytkownika z testu. Zmiana imienia dotyczy 108 fragmentów (ok. 12 700 znaków), które powstaną w bloku B razem z resztą. Poprawkę panelu sprawdzimy dopiero w grze, przy sesji na Macu.

### D71 · 2026-11-06 · E7: wyniki generowania M2
**Decyzja:** Oddajemy audio M2 z 42 oznaczonymi fragmentami z 3919. Nie generujemy ich ponownie, bo po 4 podejściach (bohaterowie po 6) wynik się nie zmienia, a przegląd nie pokazał uciętej kwestii fabularnej.

**Uzasadnienie:** Większość alarmów to zapis Whispera (nazwy, kafle). Ocena zna już te formy (`ASR_NAMES`, `TILE_LETTERS`, końcówka słowa w `tail_cut`). Niepewne zostały dwa końcowe spójniki w kawałkach kart wrogów, przed wartością luki. Szczegóły w `analysis/E7_AUDIO.md`. Końcówki sprawdzimy też uchem przy sesji na Macu.

### D72 · 2026-11-06 · E7: uwagi z gry na paczce M2
**Wynik testu:** uciszanie opisu misji i cytaty w głosie bohatera działają. Wymowę „Keli” użytkownik sprawdzi później. Sesję na Macu zagrano na paczce z pierwszą misją: wszystko działało zgodnie z założeniami, dziennika nie ma.

**Decyzja:**
- Sposób budowania paczek Windows i Mac zostaje bez zmian. Działanie paczki na Macu uznajemy za potwierdzone, E6 jest zamknięte. `analysis/E6_INSTALL.md` nie powstaje, bo nie ma dziennika.
- Zamknięcie okna w trakcie czytania wycisza głos przez 0,35 s zamiast go urywać. Nowy dźwięk skraca wyciszanie do 10 ms, więc opóźnienie startu się nie zmienia (D13).
- Odpowiedź z wyboru nie gra, gdy następna kwestia zaczyna się jej tekstem albo go zawiera. Czyta ją okno, w głosie mówcy i w całości. Okno otwiera się w tej samej chwili co zamknięcie opcji, więc ucięcia odpowiedzi nie słychać. W dziennikach zasada zadziałała 6 razy (zdarzenie `repeat`).
- Lista łupu zna nazwy wrogów z zakresu. Gra kończy nią polecenie usunięcia wroga z planszy (`REMOVE_ENTITY`). To był jedyny brak w replayu. Nowego audio nie trzeba.
- Strona odsłuchu ma najwyżej 30 fragmentów: po jednym z głosu, reszta losowo, bez odrzuconych przez automat. Odsłuch M2 odkładamy do czasu, aż zapadnie decyzja o sposobie generowania.
- Ponowna budowa paczki nie usuwa `stan/` i `logs/`, bo gra bywa zainstalowana z tego folderu. Zip ich nie zawiera.

**Uzasadnienie:** To uwagi użytkownika z gry. Rezygnacja z odpowiedzi zamiast z kwestii nie gubi tekstu, bo kwestia bywa dłuższa niż opcja. Replay ostatniej sesji pokazuje jeszcze 56 braków, ale to Q2 i samouczek, czyli teksty spoza zakresu M2.

### D73 · 2026-11-06 · E9: serwer MCP ElevenLabs i pomiar zużycia
**Decyzja:**
- Kolejny etap to test jakości głosów w ElevenLabs. OmniVoice zostaje modelem paczek, dopóki test nie wskaże innej drogi.
- Serwer `elevenlabs-mcp` 0.12.2 działa lokalnie i tylko w zakresie projektu (`.mcp.json`). Konfiguracji globalnej nie zmieniamy.
- Klucz leży w nieśledzonym `.env.elevenlabs.local`.
- Skrypty leżą w `analysis/tools/elevenlabs/`, a audio i logi w `analysis/work/elevenlabs/`. Repozytorium nie ma folderów `tools/` ani `runtime/` z planu użytkownika.
- Hooki zapisują koszt każdego płatnego wywołania: z historii konta, a w zapasie z różnicy licznika. Log trzyma SHA-1 i długość tekstu, bez samego tekstu.
- Dodatkowy hook `PostToolUseFailure` zapisuje wywołania z błędem, bo `PostToolUse` działa tylko po sukcesie.
- Stan między hookami to osobny plik na wywołanie (`usage/pending/`), a nie wspólny `pending.json`. Równoległe wywołania nie nadpisują sobie stanu.
- Bez reguł `deny`: kwestie prawne i licencyjne użytkownik rozstrzygnie w kolejnych etapach.
- Test na żywo obejmuje TTS na losowej kwestii bohatera, pomiar zużycia i własny wariant głosu. Zastępuje to neutralne zdanie z planu użytkownika.

**Uzasadnienie:** To decyzje użytkownika z QA. Układ ścieżek trzyma się zasady, że wyniki prywatne leżą w `analysis/work/`. Testy automatyczne nie łączą się z siecią, a każde płatne wywołanie wymaga zgody.

### D74 · 2026-11-07 · E9: wynik testu na żywo
**Wynik:** serwer, pomiar i własny głos działają. Cały test kosztował 325 kredytów. `eleven_v4` kosztuje 0,44 kredytu na znak, więc jedno podejście całego M2 to ok. 124 500 kredytów, czyli 98% miesięcznego limitu planu Creator. Szczegóły: `analysis/E9_ELEVENLABS.md`.

**Decyzja:**
- Hook bierze tekst i głos także z pola `dialogue`, bo modele v3 i v4 nie wypełniają `text` i `voice_id`.
- Hook pyta o historię do trzech razy, bo wpis może się spóźnić.
- Zerowa różnica licznika nie oznacza zerowego kosztu, bo licznik konta spóźnia się o około minutę. Bez wpisu w historii rekord dostaje flagę `unmeasured`.
- Procent okresu liczymy z wpisu historii, jeśli jest świeższy od licznika.
- `create_voice_from_preview` jest bezpłatne, więc hook je pomija.
- Głos `Lektor PL - Kehli test` zostaje na koncie do decyzji po odsłuchu.

**Uzasadnienie:** Pierwsze wywołanie pokazało fałszywe 0 kredytów, a tego testy bez sieci nie mogły wykryć, bo opierały się na opisie API. Po poprawce drugi TTS dał koszt zgodny z licznikiem konta.

### D75 · 2026-11-07 · Licencja i publikacja repozytorium
**Decyzja:**
- Kod, dokumentacja i raporty mają krótką licencję niekomercyjną po polsku i angielsku (`LICENSE.md`, rozstrzyga wersja polska).
- Korzystać mogą tylko osoby, które legalnie nabyły grę planszową *Descent: Legends of the Dark* (pol. *Descent: Legendy Mroku*, Fantasy Flight Games). Gra wymaga darmowej aplikacji, więc warunek dotyczy gry planszowej.
- Repozytorium może trafić publicznie na GitHub. Zdalne repozytorium dodaje użytkownik (zmienione w D82).
- W Git nie ma treści gry (tekstów, grafik, nagrań, dekompilacji), modeli ani wygenerowanego audio. `.gitignore` blokuje je w każdym miejscu repozytorium, także grafiki, bazy, dzienniki i archiwa.
- Narzędzia odtwarzają te dane lokalnie z kopii aplikacji użytkownika (`docs/ODTWORZENIE.md`).
- Wersje pakietów `.venv` są zapisane w `analysis/envs/venv.txt`. Instalacja na sucho w czystym środowisku przechodzi.
- Historia Git zostaje bez zmian. Stara wersja `analysis/REPORT.md` ma dwa krótkie cytaty z gry (kilkanaście słów), co mieści się w prawie cytatu. Adres e-mail z commitów będzie publiczny.
- `AGENTS.md` i `.codex/hooks.json` usunięte: dublowały `CLAUDE.md` i hooki z `.claude/settings.json`.

**Uzasadnienie:** Licencja może obejmować tylko utwory autora repozytorium. Prawa do tekstów, grafik i dubbingu ma wydawca i aktorzy, a warunek posiadania gry nie pozwala ich publikować. Publiczne repozytorium z treścią gry grozi zgłoszeniem DMCA i usunięciem. Skan wszystkich plików i całej historii ciągami 6 słów z tekstów gry (PL i EN) nie znalazł treści gry poza tymi dwoma cytatami.

**Zmiana 2026-11-07:** uzasadnienie o publikacji zastąpione przez D76. Zasada „Git bez treści gry, modeli i audio” zostaje.

### D76 · 2026-11-07 · Wydania na GitHub Releases
**Decyzja:**
- Wygenerowanego audio nie śledzimy w Git. Nie używamy Git LFS.
- Repozytorium ma narzędzia, które odtwarzają całe środowisko i pozwalają generować oraz klonować głosy na własne potrzeby (`docs/ODTWORZENIE.md`).
- Gotowe paczki Windows i Mac publikujemy w GitHub Releases publicznego repozytorium użytkownika. Paczka ma komplet plików jak dotąd: audio, bazę kwestii, plugin, loader, companion z Pythonem, skrypty i instrukcję.
- Wydania mogą zawierać głosy oparte na dubbingu i teksty gry. To dodatek do Descent objęty licencją tylko dla posiadaczy gry planszowej.
- Repozytorium nie ma komendy pobierania plików z wydania.
- Wydanie przygotujemy w etapie E10.
- Z `LICENSE.md` (pkt 6) znika zdanie o prywatnym użytku nagrań. Dokumentacja nie powtarza zastrzeżeń z licencji.
- Zostają reguły techniczne: Git bez treści gry, modeli i audio, raporty z kluczami i liczbami, długie teksty gry w plikach `analysis/work/`.
- D76 zastępuje prywatny użytek klonów z D06, zakaz rozpowszechniania audio z D33 i uzasadnienie D75. Stare wpisy mają adnotacje.

**Uzasadnienie:** To decyzje użytkownika z QA. Audio to najdłuższa część pracy (M2 ok. 16 h GPU) i nie odtwarza się bajt w bajt, więc gracze dostają je gotowe. Pliki wydań leżą poza historią Git (do 2 GiB na plik), więc repozytorium zostaje małe bez LFS.

### D77 · 2026-11-07 · E11: arkusz porównawczy głosów i skill ElevenLabs
**Decyzja:**
- Następny etap to arkusz porównawczy głosów (E11). Katalog treści gry przechodzi na później (E12). Sposób przechowywania i zarządzania danymi z gry dobieram sam, w projekcie i poza Git.
- Głosy z dubbingu porównujemy bez ElevenLabs: referencja z gry wobec OmniVoice. Klonów dubbingu w ElevenLabs nie robimy.
- Postacie bez dubbingu: OmniVoice wobec 3 wariantów ElevenLabs. Modele i sposób robienia wariantów ustalimy w QA po opisie modeli.
- Kwestie losuje `analysis/tools/voice_compare.py pick` (ziarno 20261107): jeden fragment, co najmniej 7 słów, do 220 znaków, gotowe audio M2 bez uwag automatu.
- Ne’Krul ma w M2 jedną kwestię, a automat zgłosił w niej uciętą końcówkę i tempo. Arkusz pokazuje ją z tą uwagą.
- Skill `elevenlabs` (`.claude/skills/elevenlabs/SKILL.md`, tylko to repozytorium) opisuje korzystanie z MCP.
- Każda odpowiedź z wywołaniem MCP kończy się blokiem zużycia: ten prompt, projekt i konto wobec limitu (`usage_report.py --mark` na początku i `--summary` na końcu).
- Hook szacuje koszt `text_to_voice` stawką 1 kredytu na znak tekstu podglądu (flaga `estimated`), bo to narzędzie nie ma wpisu w historii.

**Uzasadnienie:** To decyzje użytkownika z QA. Serwer MCP 0.12.2 przekazuje do projektu głosu tylko opis i tekst (endpoint `create_previews`, model `eleven_multilingual_ttv_v2`). Parametry `seed` i `guidance_scale` oraz model `eleven_ttv_v3` wymagałyby własnego wywołania API.

**Zmiana 2026-11-07:** sposób liczenia kosztu `text_to_voice` zastąpiony przez D78.

### D78 · 2026-11-07 · E11: warianty ElevenLabs, druga runda modeli TTS i ocena na ślepo
**Decyzja:**
- Warianty postaci bez dubbingu: 3 wyraźnie różne opisy na postać z portretu i `docs/CASTING.md`, przez MCP `text_to_voice`. Opisy są w `analysis/tools/voice_designs_e11.json`, bez osobnej akceptacji przed generowaniem. Wariant a jest najbliżej obecnej obsady, b i c zmieniają wiek, barwę i temperament.
- Każdy opis daje 3 podglądy z obiema kwestiami. Do arkusza trafia najlepszy według automatu E3: bez uciętej końcówki i dziur, potem najniższy CER.
- Koszt zatwierdzony: ok. 5,8 tys. kredytów (+20%). Głosów nie zapisujemy na koncie.
- Druga runda po ocenach: zwycięski wariant każdej z 11 postaci zapisujemy na koncie (11 z 29 wolnych miejsc) i czytamy te same kwestie modelami `eleven_v4`, `eleven_multilingual_v2`, `eleven_flash_v2_5` i `eleven_v3` (ok. 6,6 tys. kredytów przy stawce 1,0 dla modeli niezmierzonych).
- Ocena na ślepo w skali 1–5 z notatką. Próbki A–D w losowej kolejności, odsłona etykiet i wyników automatu po ocenie, eksport do `e11_oceny.json`. Przy dubbingu oceniamy podobieństwo OmniVoice do oryginału i jakość.
- Kwestie OmniVoice sklejamy w jedno nagranie (pauza 0,5 s), a wszystkie próbki arkusza wyrównujemy do -20 LUFS, żeby porównywać ten sam tekst przy tej samej głośności.
- Hook liczy `text_to_voice` zawsze stawką 1 kredytu na znak tekstu podglądu (`method: rate`), a różnicę licznika tylko zapisuje.

**Uzasadnienie:** Wybór użytkownika z QA. Przyrost licznika konta po pierwszych czterech podglądach wyniósł 733 kredyty, dokładnie 3 × 206 + 115 znaków. Licznik konta jest wspólny i spóźniony, więc przy wywołaniach z rzędu jego różnica łapała koszt sąsiednich wywołań: dwa rekordy dostały po 733 kredyty. Te rekordy poprawiliśmy w logu na stawkę.

### D79 · 2026-11-07 · E11: runda 2, cztery modele TTS jednym głosem
**Decyzja:**
- Runda 2 porównuje modele TTS, nie głosy. Bierzemy jeden wariant na postać. Przy remisie ocen bierzemy wariant bliższy portretowi i `docs/CASTING.md`: Astarra b, Kathryn a, Bruli a, Mok a, Flint a, Galgoraz a. Adelynn (remis z OmniVoice) dostaje wariant b. Wybór obsady przy remisach zostaje otwarty.
- 11 głosów zapisanych na koncie jako `Lektor PL - <postać> <wariant>`, razem 12 z 30 miejsc (z testem Kehli). Głosy zostają do decyzji o obsadzie.
- Te same kwestie czytają `eleven_v4`, `eleven_multilingual_v2`, `eleven_flash_v2_5` i `eleven_v3`, z domyślnymi ustawieniami (stability 0,5, similarity 0,75, style 0, speed 1,0) i bez tagów audio.
- Strony c1 i c2: 4 modele na ślepo i wzorzec z podglądu rundy 1 bez oceny.
- Hook dopasowuje wpis historii także po modelu i pomija wpisy już przypisane (`history_item_id`).

**Uzasadnienie:** Użytkownik chciał przejść do generowania bez rozstrzygania remisów, bo runda 2 dotyczy modeli. Zmierzone stawki (historia konta, 1921 znaków na model): v4, Multilingual v2 i v3 po 0,44 kredytu na znak, Flash v2.5 0,22. Cała runda kosztowała 2956 kredytów zamiast szacowanych 6,6 tys. Pierwsze cztery rekordy dostały ten sam wpis historii, bo tekst był ten sam, a hooki działały równolegle. Poprawiliśmy je w logu według historii konta.

### D80 · 2026-11-07 · Wynik E11: OmniVoice dla dubbingu, ElevenLabs v4 dla postaci bez dubbingu
**Decyzja:**
- Narrator (z głosem systemowym), bohaterowie z dubbingiem i złoczyńcy z dubbingiem zostają w OmniVoice.
- Postacie bez dubbingu czyta ElevenLabs `eleven_v4` z ustawieniami domyślnymi.
- Obsada postaci bez dubbingu to głosy z rundy 2, razem z wariantami przy remisach: Adelynn b, Ronan b, Astarra b, Kathryn a, Porucznik Rand a, Bruli a, Herbie c, Mok a, Banita b, Flint a, Galgoraz a (`docs/CASTING.md`). To zamyka ponowny dobór głosu Adelynn z D55.
- Głosy OmniVoice tych postaci zostają jako zapas. Głosy ElevenLabs zostają na koncie (12 z 30 miejsc).
- Przegenerowanie fragmentów tych postaci w pipeline to osobny etap (E13 w `docs/PLAN.md`), po akceptacji planu.

**Uzasadnienie:** Wybór użytkownika z QA po arkuszu E11 (`analysis/E11_VOICES.md`). Dubbing w OmniVoice dostał 4,56 za jakość i 4,22 za podobieństwo, bez kredytów. Postacie bez dubbingu: ElevenLabs 4,73, OmniVoice 1,91. W rundzie 2 v4 miał najwyższą średnią (4,36) i był najlepszy lub ex aequo u 10 z 11 postaci, przy tej samej stawce co Multilingual v2 (0,44 kredytu na znak). Między najlepszymi modelami użytkownik nie słyszał znaczących różnic. Postacie bez dubbingu w M2 to ok. 4,9 tys. kredytów.

### D81 · 2026-11-07 · E13: postacie bez dubbingu w ElevenLabs przez własną komendę
**Decyzja:**
- Fragmenty generuje komenda `python -I -m lektor eleven` w `.venv` z kluczem z `.env.elevenlabs.local`, bez MCP. Obejmuje M2 i M1 (prolog i Q1, Adelynn i Ronan).
- Jedno podejście na fragment. Ponowne (do 3) tylko przy uwagach automatu, a przy końcówce wolniej (speed 0,9, jak w D34).
- Najpierw pilot po jednym fragmencie na postać, potem reszta bez zatrzymania.
- Silnik i `voice_id` głosu są w `direction.ELEVEN_VOICES`. Klucze fragmentów zostają z OmniVoice. Podejścia ElevenLabs mają numery od 101 i leżą obok podejść OmniVoice, które zostają jako zapas.
- `select` bierze dla głosu tylko podejścia jego silnika, a medianę barwy liczy osobno dla silnika. M2 przejmuje z M1 podejścia ElevenLabs fragmentów o tym samym id, więc M1 generujemy pierwsze.
- Wynik w PCM 24 kHz, w próbkowaniu manifestu. Manifest podaje model każdego fragmentu.
- Automat ocenia barwę wobec nagrania v4 z rundy 2 E11, a tempo wobec tempa v4 przy speed 1,0 (14,7 znaku na sekundę, mediana z E11).
- Koszt każdego wywołania trafia do logu zużycia jako `lektor_eleven`, z wpisu historii konta wskazanego nagłówkiem `history-item-id`.
- Limit etapu to zatwierdzony szacunek +20% (ok. 5,9 tys. kredytów), pilnowany opcją `--max-credits`.

**Uzasadnienie:** Wybór użytkownika z QA. Komenda jest wznawialna, liczy koszt jak hook MCP i przyda się przy całej grze. Pilot (11 fragmentów, 303 kredyty) przeszedł automat bez uwag. Wynik: 156 fragmentów w manifestach (M1 16, M2 140), 163 wywołania, 5411 kredytów (0,44 na znak, w tym 7% na ponowne podejścia). Automat zostawił 4 uwagi u Adelynn, wszystkie to fałszywe alarmy Whispera. Szczegóły: `analysis/E13_AUDIO.md`.

### D82 · 2026-11-08 · E10: publiczne repozytorium i wydanie v0.2.0
**Decyzja:**
- E10 idzie teraz, po E13 i przed E12. Wydanie obejmuje M2 z głosami postaci bez dubbingu z E13.
- Repozytorium `wiQ1999/descent-lektor-pl` jest publiczne. Zdalne repozytorium, wypchnięcie i wydanie robi Claude przenośnym GitHub CLI z `analysis/work/bin/` z konfiguracją w `analysis/work/bin/gh-config`, bez zmian w globalnej konfiguracji Git. Loguje się użytkownik (`gh auth login`), Claude nie widzi tokenu. Zmienia D75 (zdalne repozytorium dodaje użytkownik) i zakres E10 (publikację robi użytkownik).
- Tag `v0.2.0`, wydanie oznaczone jako pre-release: Q9 i SQ2 nie mają jeszcze audio (D69), a sesja przy stole na Macu jest otwarta (D61, E7).
- Historia Git zostaje bez zmian: z dwoma krótkimi cytatami w starej wersji `analysis/REPORT.md` (D75) i adresem e-mail konta GitHub użytkownika w commitach.
- Każda paczka ma `LICENSE.md`, `UZNANIE_AUTORSTWA.md` (OmniVoice, Higgs Audio v2, ElevenLabs, dubbing i teksty gry, Doorstop, Python i pakiety) i tekst licencji Doorstop w `licencje/`. Folder `loader/` zostaje bez zmian, bo instalator kopiuje go do gry.
- Opis wydania podaje zakres scenariuszy, rozmiary i sumy SHA-256 paczek. `INSTRUKCJA.md` ma zakres M2 i miejsce na dysku po rozpakowaniu.

**Uzasadnienie:** Prośba użytkownika po lokalnym teście paczki M2 i wybory z QA. Wagi OmniVoice (CC BY-NC) i tokenizer Higgs Audio v2 (Boson Higgs Audio 2 Community License) wymagają uznania autorstwa, a CC BY-NC także użytku niekomercyjnego. Wydanie jest niekomercyjne, a uznanie autorstwa jest w każdej paczce. Audio ElevenLabs powstało w płatnym planie. Doorstop (LGPL 2.1) wymaga tekstu licencji i dostępu do źródeł, stąd plik w `licencje/` i link do wydania źródłowego. Skan historii (66 commitów, ciągi 5 słów ze wszystkich tekstów gry PL i EN) znalazł tylko dwa cytaty z D75 i żadnych kluczy API ani tokenów.

### D83 · 2026-11-08 · E14: reszta gry, kolejność i obsada
**Decyzja:**
- Następny etap to reszta gry (E14). Najpierw kwestie postaci bez dubbingu w ElevenLabs, potem pozostałe kwestie narratora i postaci z dubbingiem lokalnie w OmniVoice.
- Generowanie idzie paczkami: w ElevenLabs paczka na postać, w OmniVoice paczka na misję. Postęp pokazuje, ile zrobiono i ile czasu zostało.
- Złoczyńcy z samymi okrzykami dubbingu (Zachareth, Reneyr, Greysdon, Navoth, Levirax, Gilliam, Vraskhar) dostają klon OmniVoice z okrzyków, jak Ne’Krul i Xenith. ElevenLabs tylko wtedy, gdy klon wypadnie słabo w ocenie użytkownika.
- Obsada 18 nowych postaci z udziałem użytkownika: jeden opis z portretu i kontekstu kwestii, jeden projekt głosu ElevenLabs, 2 losowe fragmenty. Arkusz pokazuje portret, opis i fragmenty, dotychczasowe głosy oraz głosy OmniVoice nowych postaci i złoczyńców, żeby dla każdej postaci wybrać silnik.
- Plan E14 zaakceptowany 2026-11-08.
- Testowy głos Kehli zostaje usunięty z konta ElevenLabs.

**Uzasadnienie:** Wybory użytkownika z QA po szacunku `analysis/E14_NO_DUB_SCOPE.md`: 129,1 tys. znaków postaci bez dubbingu poza M2, w tym 27,5 tys. złoczyńców z okrzykami. Wariant z OmniVoice dla złoczyńców kosztuje ok. 57 tys. kredytów z obsadą i mieści się w 30 miejscach na głosy. Wszystko w ElevenLabs to ok. 74 tys. i 37 miejsc.

### D84 · 2026-11-08 · E14: obsada po rundzie 1 arkusza
**Decyzja:**
- Postacie bez dubbingu gry czyta tylko ElevenLabs. Głosów OmniVoice dla nich nie robimy.
- Przyjęte głosy ElevenLabs (13): Magrit, Alys, Greigory, Button, Laurel, Arden, Veta, Trevalyn, Balthain, Ducard, Pryor, Grace i Drys.
- Nowy wariant do ponownej oceny (5): Waiqar (doświadczony wojownik), Morant (inny wariant), Delphyndra (smoczy, nie ludzki), Nara (kobieta ork), Meza (mniej ludzki, hybryda).
- Przyjęci złoczyńcy w OmniVoice (5): Zachareth, Reneyr, Greysdon, Navoth i Vraskhar. Nowy wariant: Levirax (przeciągane końcówki jak u gada) i Gilliam (bardziej przerażony).
- Testowy głos „Lektor PL - Kehli test” usunięty z konta 2026-11-08. Gdy w rundzie 2 wybierzemy nowy wariant, głos tej postaci z rundy 1 usuwamy z konta i zapisujemy nowy.
- Głosy i voice_id: `docs/CASTING.md`.

**Uzasadnienie:** Oceny użytkownika z arkusza `e14_oceny.json`: w ślepym porównaniu ElevenLabs wygrał u każdej postaci i słychać, który to model, bo ma lepszą jakość. Uwagi przy 5 postaciach i 2 złoczyńcach wymagają innego wariantu. Konto ma 30 z 30 miejsc, więc nowe głosy zastępują stare.

### D85 · 2026-11-08 · M3: komunikaty gry czyta narrator
**Decyzja:**
- W m3 komunikat gry doklejony po pustym wierszu do kwestii postaci (zasoby, złoto, przychylność, legendy, żetony, rozdziały) czyta narrator jako osobny segment. Postać czyta tylko swoją wypowiedź.
- Tekst WIELKIMI literami w m3 czytamy zwykłą pisownią zamiast go wycinać. Liczby rzymskie zamieniamy na słowa („akt drugi”). Pomijamy tylko wskazówki „X WYBIERA…”.
- M1 i M2 budują się bez zmian.

**Uzasadnienie:** Uwaga użytkownika przy Zacharecie: kwestia „Do waszych zasobów dodano…” brzmi jak dla narratora. Komunikaty systemowe czyta narrator od D36. Przegląd bazy pokazał, że normalizacja wycinała komunikaty wielkimi literami tylko w części i postać czytała resztki, np. „W AKCIE jeden Z”. Wybór z QA: komunikaty czyta narrator. Wynik: 87 kwestii z komunikatem narratora (69 różnych komunikatów, 5 w zakresie M2), 39 kwestii z odzyskanym tekstem wielkimi literami, fragmentów +183 i −91 (ok. 15 tys. znaków, głównie narrator).

### D86 · 2026-11-08 · Wstawki sceniczne w kwestiach: etap po E14
**Decyzja:**
- Wstawki w nawiasach z opisem zachowania postaci zbieramy teraz i poprawiamy w osobnym etapie E15, po nagraniu całej gry.
- E15 rozważy dwa warianty: postać pomija wstawkę albo wstawkę czyta narrator.
- Listę daje `analysis/tools/inserts_scan.py`, raport `analysis/E14_INSERTS.md`.

**Uzasadnienie:** Prośba użytkownika po odsłuchu arkusza E14. Skan m3: 264 wstawki w kwestiach postaci (prawie wszystkie to ta sama jednowyrazowa wstawka na początku kwestii) i 28 w kwestiach narratora. Do E15 postać czyta wstawkę razem z kwestią, więc E15 wymaga ponownego generowania tych kwestii.

### D87 · 2026-11-08 · E14: obsada po rundzie 2 arkusza
**Decyzja:**
- Przyjęte nowe głosy ElevenLabs: Waiqar i Morant (ocena 4). Zapisane jako „Lektor PL - <postać> E14 r2”, a ich głosy z rundy 1 usunięte z konta (zgoda z QA, D84).
- Przyjęte warianty złoczyńców (ocena 5): Levirax `levirax_v2a` (monolog jak w rundzie 1, tempo 0,85) i Gilliam `gilliam_v2b` (referencja z rundy 1 z drżeniem).
- Delphyndra, Nara i Meza (ocena 1): runda 3 z trzema wyraźnie różnymi opisami na postać (`el3` a, b, c w `voice_designs_e14.json`). Arkusz pokazuje z każdego opisu jeden podgląd: przy równym CER ten z F0 najbliżej 200 Hz.
- Głosy tych trzech postaci z rundy 1 zostają na koncie do wyboru w rundzie 3.

**Uzasadnienie:** Oceny użytkownika z arkusza `e14r2_oceny.json` i prośba o po 3 warianty dla głosów z niską oceną. Uwagi z rundy 2: Delphyndra brzmi jak mężczyzna (podgląd miał 98 Hz, bo arkusz wybierał tylko po CER), Nara nie brzmi jak kobieta ork, a Meza ma być chłodna i demoniczna. Koszt rundy 3: 9 projektów, ok. 2 tys. kredytów.

### D88 · 2026-11-08 · E14: obsada po rundzie 3 arkusza
**Decyzja:**
- Przyjęte głosy (ocena 5): Nara z opisu c (stara orczyca, zdarty głos) i Meza z opisu a (lodowaty szept z demonicznym podtonem). Zapisane jako „Lektor PL - <postać> E14 r3”, a głosy z rundy 1 usunięte z konta.
- Delphyndra: runda 4 z pięcioma bardzo różnymi opisami głosu potężnej smoczycy (`el4` a–e w `voice_designs_e14.json`). Na stronie jest dla porównania Levirax, żeby dwie smoczyce w grze brzmiały różnie.
- Głos Delphyndry z rundy 1 zostaje na koncie do wyboru w rundzie 4. Podglądy nie zajmują miejsc, więc liczba wariantów nie zależy od wolnych miejsc (29 z 30 zajętych).

**Uzasadnienie:** Oceny użytkownika z arkusza `e14r3_oceny.json`. Delphyndra nadal nie pasuje, a głos ma przypominać potężnego smoka płci żeńskiej. Koszt rundy 4: 5 projektów, ok. 1,2 tys. kredytów.

### D89 · 2026-11-08 · E14: Delphyndra, runda 5 z efektem smoka
**Decyzja:**
- Runda 5 dla Delphyndry: pięć opisów głosu głębokiego i chropawego (`el5` a–e). Arkusz bierze z każdego opisu podgląd z F0 najbliżej 140 Hz, nie niżej niż 120 Hz.
- Obok każdego wariantu jest ta sama próbka z efektem smoka zrobionym lokalnie (`dragon_fx` w `voice_compare_e14.py`):
  - ton niżej o 3 półtony razem z formantami;
  - bas oktawę niżej pod filtrem 300 Hz;
  - chrypa z nasycenia;
  - pogłos jaskini 1,6 s.
- Jeśli wygra wersja z efektem, dodanie efektu do pipeline’u dla kwestii Delphyndry będzie osobną decyzją przed generowaniem.

**Uzasadnienie:** Uwaga użytkownika po rundzie 4: głos ma być głęboki i chropawy, podobny do smoka z filmu „Hobbit”. Taki głos w filmie powstał z obróbki dźwięku. Projekt głosu ElevenLabs przy bardzo niskim tonie daje głos męski (98 Hz w rundzie 2), więc niski ton uzyskujemy też efektem, a nie tylko opisem. Koszt rundy 5: 5 projektów, ok. 1,2 tys. kredytów. Efekt nie kosztuje kredytów, a automat ma po nim CER ≤ 0,4%.

### D90 · 2026-11-08 · E14: Delphyndra, runda 6 bez efektu
**Decyzja:**
- Runda 6 dla Delphyndry: pięć opisów `el6`. Każdy zaczyna się od słów „huge, bloodthirsty female dragon” i kilka razy podkreśla kobiecy głos. Efekt smoka z D89 odpada.
- Arkusz bierze z każdego opisu podgląd z F0 najbliżej 190 Hz i nie niżej niż 160 Hz, bo część głosów z rundy 5 brzmiała jak męska.

**Uzasadnienie:** Uwaga użytkownika po rundzie 5: głosy nie przypominają smoka, a część z nich brzmi jak męska. Prośba, by zapytanie do MCP wprost mówiło o wielkiej, krwiożerczej smoczycy. Każdy opis daje zwykle jeden lub dwa podglądy około 120–150 Hz i jeden powyżej 200 Hz, więc próg 160 Hz odcina głosy podobne do męskich. Koszt rundy 6: 5 projektów, ok. 1,2 tys. kredytów.

### D91 · 2026-11-08 · E14: Delphyndra, runda 7 jako mieszanka Leviraxa i próbki C
**Decyzja:**
- Głos Delphyndry łączymy z dwóch źródeł: klonu Leviraxa z dubbingu i próbki C z rundy 6 (podgląd ElevenLabs z opisu `el6` a).
- Mieszanka to klon OmniVoice z referencji sklejonej z obu głosów. Oba wycinki są przycięte na granicach słów (Whisper ze znacznikami słów), mają wyrównaną głośność i transkrypcję z tych samych wycinków (`refs7` w `voice_compare_e14.py`).
- Arkusz ma cztery proporcje:
  - więcej Leviraxa: 7,5 s + 2,4 s;
  - po równo: 4,6 s + 4,6 s;
  - po równo w tempie 0,85 jak wybrany Levirax;
  - więcej próbki C: 3,5 s + 6,3 s.
- Nagrania z błędem automatu dostają ponowne podejścia z innymi ziarnami (`retake7`, `pick7`).
- Jeśli wygra mieszanka, Delphyndrę czyta OmniVoice, co jest wyjątkiem od D84. Zapiszemy to po wyborze.

**Uzasadnienie:** Uwaga użytkownika po rundzie 6: próbka C jest najciekawsza, ale to wciąż nie to. Prośba o połączenie jej z głosem Leviraxa. ElevenLabs nie łączy głosów przez MCP, a klon ElevenLabs z nagrań dubbingu wymaga osobnej zgody (prawa do głosu, skill `elevenlabs`). Lokalny klon OmniVoice z dubbingu stosujemy dla złoczyńców od D19 i nie kosztuje kredytów. Mieszanka z przewagą próbki C we wszystkich 7 podejściach pomija dwa krótkie okrzyki we fragmencie 2 (CER 20%). Pozostałe mają CER 0.

### D92 · 2026-11-08 · E14: Delphyndra, runda 8 z nowym profilem i trzema klonami Leviraxa
**Decyzja:**
- Profil Delphyndry (`brief` w `voice_designs_e14.json`) piszemy od nowa z portretu. To ciężka bestia, a nie ekscentryczna dama:
  - krzywe kły, z pyska kapie zielona, żrąca ślina;
  - mosiężny gogiel na oku i mechaniczny szpon;
  - głos zwierzęcy i mroczny: gardłowy, mokry od śliny, z warczeniem, sapaniem i sykiem; kobiecy, ale nieludzki.
- Poprzedni profil zostaje w `brief_r1`.
- Z nowego profilu powstaje jeden opis `el8` (`text_to_voice`, 243 kredyty). Arkusz pokazuje wszystkie trzy podglądy, bo każdy to inny głos, a automat żadnego nie odrzucił.
- Trzy klony Leviraxa w OmniVoice różnią się referencją, bo klon przejmuje z niej wysokość, chrypę i syk (`refs8` w `voice_compare_e14.py`):
  - olbrzymka: monolog 4 półtony niżej, tempo 0,85;
  - bestia: monolog 2 półtony niżej z warczeniem (warstwa oktawę niżej i chrypa `roughen`), tempo 0,9;
  - gadzina: ciche, syczące okrzyki z wariantu `levirax_v2b` z dodanym sykiem, tempo 0,8.
- Nagrania z błędem automatu dostają ponowne podejścia jak w rundzie 7 (`retake8`, `pick8`).
- Wybór klonu oznacza, że Delphyndrę czyta OmniVoice (wyjątek od D84). Zapiszemy to po wyborze.

**Uzasadnienie:** Uwaga użytkownika po rundzie 7: głos wciąż kompletnie nie pasuje do postaci. Prośba o profil od portretu, głos bardziej zwierzęcy i mroczny oraz trzy mocno różne klony Leviraxa. Stary profil opisywał ekscentryczną wynalazczynię i prowadził opisy ElevenLabs w stronę ludzkiego głosu. Portret pokazuje bestię. Obróbka referencji zamiast gotowego nagrania daje klon z naturalną intonacją. Efekt nałożony po generowaniu w rundzie 5 nie przekonał.

Wyniki automatu: wszystkie sześć wariantów ma CER 0 i nie ma uciętych końcówek. Gadzina potrzebowała ponownego podejścia we fragmencie 1: pierwsze miało CER 14%, wybrane ziarno 17. Mediana F0:
- podglądy ElevenLabs: 116, 119 i 269 Hz;
- klony: olbrzymka 90 Hz, bestia 107 Hz (jak Levirax), gadzina 230 Hz.

Najniższe głosy mogą brzmieć męsko, a o tym rozstrzyga odsłuch.

### D93 · 2026-11-08 · E14: Delphyndra, runda 9 z poprawkami klonu B
**Decyzja:**
- W rundzie 8 wygrała próbka B, czyli olbrzymka: klon Leviraxa 4 półtony niżej. Runda 9 ją poprawia.
- Źródło robotycznego brzmienia: `librosa.effects.pitch_shift` to wokoder fazowy. Rozciąga czas i zostawia w referencji metaliczny pogłos, a klon go przejmuje.
- Ton obniżamy teraz samym przepróbkowaniem, jak wolniejsza taśma. Ton i formanty spadają razem, bez artefaktów, a referencja wydłuża się o 2^(n/12).
- Wydłużenie wyrównuje mnożnik `speed`, bo OmniVoice liczy długość nagrania z tempa referencji (`clone_kw`).
- PSOLA odrzuciliśmy po próbie: pYIN uznaje za dźwięczną tylko połowę ramek chropawego głosu Leviraxa, więc zmiana tonu działała tylko częściowo.
- Pięć wariantów, wszystkie z monologu Leviraxa w tempie 0,85:
  - bez artefaktów: ton i gardło jak w B;
  - to samo z instrukcją OmniVoice „female” obok klonu;
  - 3 półtony niżej zamiast 4, z instrukcją „female”;
  - jak bez artefaktów, z miękkim tchnieniem w referencji;
  - barwa jak B: te same nagrania co „bez artefaktów”, z korektorem liniowo-fazowym (najwyżej ±12 dB, wygładzenie 1/3 oktawy) z ich widma do widma nagrań B (`eq9`).
- Piąty wariant jest potrzebny, bo klon z przepróbkowanej referencji wychodzi ciemniejszy od B (środek widma ok. 1600 zamiast 2340 Hz), choć same referencje mają podobną jasność. Korektor na referencji tego nie zmienił, a na nagraniach przywraca rozkład pasm B.
- Dla porównania arkusz ma Leviraxa i B z rundy 8.
- Wyniki automatu: wszystkie warianty bez uciętych końcówek. CER wynosi 0, poza tchnieniem z 6% we fragmencie 2 (poniżej progu 10%). Długość nagrań jest jak w B, więc wyrównanie tempa działa. Mediana F0 81–91 Hz (B: 90 Hz).

**Uzasadnienie:** Uwaga użytkownika: B momentami brzmi robotycznie. Niska barwa pasuje, ale głos ma dostać trochę kobiecego charakteru przy tej samej barwie. Przepróbkowanie usuwa przyczynę, zamiast ją maskować. Instrukcja „female” to jedyny sposób w OmniVoice, żeby nadać kobiecy charakter bez zmiany referencji. Model przyjmuje ją razem z klonem, bo opis stylu i referencja to osobne części wejścia.

### D94 · 2026-11-08 · E14: Delphyndra w OmniVoice, obsada A3 zamknięta
**Decyzja:**
- Delphyndrę czyta klon OmniVoice `delph_b_jasniej`, czyli próbka A z rundy 9:
  - referencja to monolog Leviraxa przepróbkowany 3 półtony niżej, transkrypcja bez zmian (`refs9.json`);
  - instrukcja OmniVoice „female” obok klonu;
  - tempo 0,85 × wydłużenie referencji 1,189.
- To wyjątek od D84: jedyna postać bez dubbingu w OmniVoice.
- Pipeline fazy B dostaje dla głosu instrukcję i mnożnik tempa, które dziś ma tylko `voice_compare_e14.py` (`clone_kw`).
- Zakres: 16 fragmentów, 1675 znaków, tylko w misji `a2_q6`. Levirax mówi w `a1_q10`, `a2_q7` i `a2_q11`, więc podobne głosy nie spotkają się w jednej scenie.
- Paczka ElevenLabs fazy B1 bez Delphyndry: 1027 nowych fragmentów, 99,8 tys. znaków (11 głosów E13: 25,4 tys., 17 głosów E14: 74,4 tys.).

**Uzasadnienie:** Ostateczny wybór użytkownika po rundzie 9. Żaden z 6 rund opisów ElevenLabs nie dał głosu smoczycy, a klon Leviraxa z kobiecym charakterem tak.

### D95 · 2026-11-09 · E14: start fazy B
**Decyzja:**
- Głos ElevenLabs Delphyndry z rundy 1 (`1sr70RNkbV4TmYCh7tKG`) usunięty z konta: 28 z 30 miejsc.
- Wstawki sceniczne wycinamy z kwestii postaci już teraz (`build.drop_inserts`), przed generowaniem:
  - znika wstawka na początku zdania: 263 kwestie, wszystkie z jedną wstawką o mruganiu;
  - krótkie wtrącenie w środku zdania zostaje, bo to mowa postaci (1 kwestia);
  - w obu wariantach E15 postać wstawki nie czyta, więc E15 zmieni tylko kwestie narratora albo dołoży narratora przed kwestią (D86).
- B1 zatwierdzone w całości: 28 głosów, 1027 fragmentów, 99,7 tys. znaków, ok. 44 tys. kredytów, z ponownymi ok. 48 tys. Limit to 58 tys. kredytów na całe wydanie (`MAX_CREDITS` w `analysis/tools/e14_run.sh`), liczony od nowa przed każdym wsadem.
- B2 obejmuje całość w kolejności gry: akt 1, akt 2, potem części wspólne (wydarzenia, sprzęt, wrogowie, system). Fragment należy do pierwszej paczki, w której występuje (`lektor.progress`). Użytkownik nie sprawdza paczek po drodze.
- Postęp pokazuje `lektor progress --release m3`: części i paczki, znaki, godziny GPU, kredyty, czas do końca. Skrypt co 10 min zapisuje go do `analysis/work/audio/m3/progress.md`.
- Klony E14 w bazie referencji (`voice_compare_e14.py adopt`): 8 głosów.
  - Levirax ma styl z tempem 0,85.
  - Delphyndra ma instrukcję „female” i tempo 1,0108 (0,85 × wydłużenie referencji 1,189).
  - Styl wchodzi do klucza fragmentu (`build.voice_tag`). `synth` mnoży przez niego tempo pierwszych podejść i przekazuje instrukcję, a ponowne podejścia biorą tempo z zapisanego podejścia.
- ElevenLabs zapisuje stan w `takes_eleven.jsonl`, bo oba silniki działają naraz. `load_state` czyta oba dzienniki i pomija urwany wiersz.
- Baza `m3` po zmianach ma 17 956 fragmentów, z czego 3915 przejmujemy z M2. Do zrobienia zostaje:
  - OmniVoice: 13 014 fragmentów, 20 512 podejść, 1,62 mln znaków, ok. 107 h GPU bez ponownych podejść;
  - ElevenLabs: 1027 fragmentów.

**Uzasadnienie:** QA 2026-11-09 przyniosło cztery decyzje:
- usunięcie starego głosu;
- wycięcie wstawek teraz;
- zatwierdzenie całego B1;
- B2 w kolejności gry, akt po akcie, bez sprawdzania przez użytkownika, z postępem zwracanym przez skrypt.

Wycięcie teraz oszczędza ponowne generowanie 263 kwestii w E15.

### D96 · 2026-11-11 · E14: wydanie częściowe na partię ze znajomymi
**Decyzja:**
- Wydanie v0.3.0 obejmuje akt 1 i części wspólne (sprzęt, wrogowie, system).
  - Zapis gry ze slotu 5 to akt 1 po scenariuszach Q1–Q5 i SQ1, z aktywnymi Q6–Q8, EC1 i EC3.
  - Akt 2 i reszta gry przyjdą w następnym wydaniu, po uwagach z partii.
- Generowanie aktu 2 zatrzymane 2026-11-10 przy 11 723 z 20 511 podejść. Akt 1 był gotowy w całości. Podejścia aktu 2 zostają na następne wydanie.
- Części wspólne dogenerowane: 207 podejść (`generate --acts 3`).
- ElevenLabs: klucz API ma własny limit 60 tys. kredytów i wyczerpał go po 804 z 1027 fragmentów (33 813 kredytów). 223 fragmenty zostają bez głosu, w tym 43 w akcie 1 (Q10, Q11, wydarzenia 9A i 10A, dwie sceny). Companion czyta tam resztę kwestii albo ją pomija.
- Ocena dopasowana do terminu (13:00):
  - wszystkie podejścia aktu 1 i części wspólnych przechodzą szybką ocenę bez Whispera: cisza, tempo, końcówka z energii, barwa, pauzy (`evaluate --no-asr`, `evals_quick.jsonl`);
  - Whisper w fp32 ocenia ok. 2,3 s na podejście, 3× szybciej niż fp16 (`evaluate --fp32 --until`). Kolejność: ponowne podejścia, pierwsze podejścia od zapisu w kolejności gry, misje i wydarzenia już rozegrane w zapisie (`--later`), pozostałe podejścia bohaterów;
  - `select` łączy obie oceny, a przy tych samych uwagach wygrywa podejście sprawdzone Whisperem; `choice.json` ma pole `asr`;
  - jedna runda ponownych podejść: 73 fragmenty OmniVoice odrzucone po pierwszej ocenie (2 fragmenty ElevenLabs czekają na limit), ocena nowych podejść szybka i Whisperem, a potem Whisper dalej w kolejności gry do 11:45.
- Paczki mają audio w FLAC (bezstratnie). WAV dałby ok. 2,9 GB i przekroczył limit 2 GiB pliku w GitHub Releases.
- Paczki Windows i Mac.
- Wynik:
  - paczka ma 9779 fragmentów; 6559 z 6602 kwestii aktu 1 i części wspólnych ma pełne nagranie, brakuje tylko 43 kwestii ElevenLabs (`release_coverage.py`);
  - po rundzie ponownych podejść automat odrzuca 79 fragmentów (przed nią 122); paczka bierze dla nich najlepsze podejście;
  - Whisper sprawdził 5401 z 9779 wybranych podejść, razem z przejętymi z M2 (Q1, Q6–Q8); z nowych to Q9–Q11 i część Q12.

**Uzasadnienie:**
- Użytkownik prosił 2026-11-10 o skrócenie prac do terminu, z oceną, ponownymi podejściami i raportem.
- Paczka ma w pełni obsłużyć partię od zapisu w slocie 5, a pozostałe dialogi powstaną później.
- QA 2026-11-10 przyniosło trzy decyzje: zakres akt 1 i części wspólne, brakujące kwestie ElevenLabs bez głosu, paczki Windows i Mac.
- Termin przesunięty po restarcie laptopa na 2026-11-11 13:00.
- Pełna ocena Whisperem w fp16 trwa ok. 7,6 s na podejście, czyli ok. 18 h dla aktu 1, więc się nie mieści.

### D97 · 2026-11-11 · E14: uwagi z partii, okno ataku
**Decyzja:**
- Przyczyny ciszy i błędów z partii zapisujemy w `analysis/E14_PARTY.md`: co lektor pomija, ile, dlaczego i gdzie w kodzie.
- W oknie ataku lektor czyta tylko aktywację zdolności przedmiotu: nazwę i opis, bez liczby obrażeń.
- Kolejność poprawek i zakres ponownego generowania (całość od początku albo od konkretnej misji) użytkownik ustali później.
- Okno otwarte w trakcie odpowiedzi bohatera po wyborze (D48) czeka na wyjaśnienie z przykładem z sesji testowej. W partii na Macu nie zgubiło żadnego okna.

**Uzasadnienie:** QA 2026-11-11 po partii ze znajomymi.
- Okno ataku: opis zdolności to tekst do przeczytania, a liczby gracze widzą na ekranie.
- Zrzut 4: użytkownik słyszał inną nazwę wroga niż na kartach. Przyczyna to starsza tabela tekstów w naszej bazie.

### D98 · 2026-11-12 · E14: poprawki bazy m3 po partii
**Decyzja:** Baza `m3` przebudowana z poprawkami danych z `analysis/E14_PARTY.md`. Zmiany działają tylko w wydaniu `m3`, więc `m1` i `m2` budują się jak dotąd.
- Tekst klucza z kilku tabel CSV bierzemy z tabeli, którą gra wczytuje później (`game.CSV_ORDER`, kolejność z `I2.Loc.LocalizationManager.AllCSVPaths`). W bazie zmienia to tylko nazwę `ENEMY_BANDIT_CRAZED_1_SING`, a z nią 414 wartości luk i listę łupu.
- Luka `ListOfKeys` ma odwołanie do listy kluczy (`Data.Keys`), a jej wartości to zawartość list tekstowych blackboardu grafu. Nowe wartości: 6 przy `ARGUMENT_1` (moneta w studni) i 6 przy `TERRAIN_WELL_GALADEN_TEST_FAIL`.
- Luka `_currDefenseKey` w `UI_ENEMYDEFENSIVE_REMINDER` dostaje wszystkie 62 klucze `ENEMY_DEFEND_*`.
- Podglądy obiektów (`GameInteractable.PreviewKey` bez podglądu domyślnego i bez grafu podglądu) to nowe kwestie narratora: 245 kluczy w grupach misji, kategoria `komunikat_questu` (z bundli terenu `walka_teren`). Komponent rozpoznajemy po polach, bo pamięć klas w `Game.behaviours` ma klucz względny do bundla i myli klasy komponentów sceny (35% komponentów; modele danych bez błędów).
- Przełącznik `walka_teren` zamiast `nagrody` dla `UI_ENEMYDEFENSIVE_REMINDER` i `TACTIC_PHASE_DESCRIPTION` (`direction.KEY_TOGGLES`).
- Wynik: 12 867 kluczy (+245), 18 249 fragmentów (+306, ok. 34 tys. znaków, sam narrator), 13 fragmentów wartości zastąpionych kwestiami podglądów. Poprzednia baza: `m3.before_d98.sqlite`.
- Nowe fragmenty czekają na generowanie. Zakres i moment generowania ustali użytkownik (D97).

**Uzasadnienie:**
- Prośba użytkownika 2026-11-12 o aktualizację bazy według ustalonych poprawek.
- Sprawdzenie na dziennikach z partii: wszystkie okna oprócz trzech zamierzenie cichych mają pełne rozwiązanie w nowej bazie (wcześniej 15 okien z ciszą albo brakami i 1 ze złą nazwą).

### D99 · 2026-11-12 · E14: diagnostyka companiona
**Decyzja:**
- Okno czekające na koniec odpowiedzi z wyboru (D48), które nie zagra, zostawia w dzienniku wpis `porzucone` z powodem (`zamknięte`, `nowe_okno`, `scena`). Podsumowanie liczy je w `dropped_windows`.
- Kwestia bez niczego do czytania ma wynik `pusta` zamiast `brak_audio` i nie obniża pokrycia.

**Uzasadnienie:** Zgoda użytkownika 2026-11-12 na wnioski 1–2 z `analysis/E14_PARTY.md`. Cisza zamierzona i cisza z błędu wyglądały w dzienniku tak samo, a porzucone okno nie zostawiało śladu.

### D100 · 2026-11-12 · E14: pomijanie okna po wyborze, okno ataku
**Decyzja:**
- D48 zostaje z jedną zmianą: gdy gracz zamknie okno czekające na koniec czytanej opcji, lektor ucina opcję, a następne okno czyta od razu (`director._close`).
- Okno ataku: lektor czyta nazwę i opis każdej aktywowanej zdolności broni i talizmanu (D97), bez liczb. Wymaga hooka na `UIAbilityTrigger.SyncTo` w pluginie, nowych kwestii w bazie i testu w grze na Windows i Macu.
- Zdolności mają własny przełącznik `zdolności`, domyślnie włączony.

**Uzasadnienie:** QA 2026-11-12 po wyjaśnieniu w `analysis/E14_PARTY.md`.
- D48: przy studni w Q1 wynik testu zagrałby od 3,2 s zamiast przepaść. Bez zmiany dla graczy, którzy czekają na koniec opcji.
- Okno ataku: opis mówi, co zrobiła zdolność. Ataki są częste, więc osobny przełącznik pozwala wyłączyć same zdolności.

### D101 · 2026-11-12 · E16: paczka testowa Q1–Q2
**Decyzja:**
- Paczka testowa dla rozgrywek Q1 i Q2 z otoczeniem: prolog, Q1, Welcome Home, Q2, opisy misji na mapie, miasto i wydarzenia miejskie, podróże aktu 1, wydarzenia 2A i 2B, wrogowie, sprzęt, komunikaty systemowe.
- Test 1: wypowiedzi postaci w oknach narratora czyta postać wskazana w tekście albo w kontekście. Mówca jednorazowy bez imienia dostaje nowy głos, losowo zaprojektowany w OmniVoice, wyraźnie różny od narratora i innych nowych głosów.
- Test 2: narrator ma jedno tempo 1,4 (dotąd 1,2–1,4 zależnie od długości), także w wartościach luk. Narracja scen fabularnych zostaje w tempie naturalnym.
- Okno ataku (D100) wchodzi do paczki z nowym źródłem w pluginie.
- Nagrania bez zmian zostają z poprzedniego generowania. Nowe i poprawione nagrania powstają tylko w OmniVoice.
- Paczka tylko dla Windows, bez wydania na GitHub. Generowanie i testy idą bez pytań do końca.
- Zmiany działają w osobnym wydaniu `t1`, więc `m3` zostaje bez zmian.

**Uzasadnienie:** Prośba i QA użytkownika 2026-11-12 przed rozgrywkami testowymi.

**Wykonanie (2026-11-13):** po trzech rundach `e14_run.sh` odrzucone nowe fragmenty zakresu dostały trzy dodatkowe rundy (`analysis/tools/extra_retakes.py`). Po nich zostało 21 krótkich fragmentów, do których paczka bierze najlepsze z siedmiu podejść. Odrzucone fragmenty przejęte z `m3` zostają bez zmian. Lista do odsłuchu jest w `analysis/E16_TEST.md`.

### D102 · 2026-11-13 · E16: poprawki po teście t1 w Q1
**Decyzja:**
- Cel misji czytany w oknie komunikatu nie gra drugi raz: companion pomija zdarzenie zmiany celu, gdy okno przeczytane w ciągu `DUP_S` zawiera tekst celu (bez licznika). Reguła obejmuje okna `*_UPDATE` i warianty klucza celu.
- Wykrywanie mowy w oknach narratora (`speakers.py`) ma dwie nowe reguły:
  - akapit zaczyna się od wypowiedzi bez półpauzy, a pierwsza półpauza otwiera wtrącenie z czasownikiem mówienia („– mówi X”);
  - list albo wypowiedź w cudzysłowie „…” z pełnym zdaniem czyta autor wskazany w narracji tuż przed cytatem, a bez autora cytat zostaje narracją.
- Okno ataku czyta też opis obrony wroga (`TextDefensive`, `ENEMY_DEFEND_*`), raz na okno, z przełącznikiem `zdolnosci`.
- Opcje wyboru z półpauzą i cytaty bez autora zostają bez zmian.
- Nowa paczka testowa `t1` dla Windows, bez wydania na GitHub.

**Uzasadnienie:** test w grze 2026-11-13, zrzuty l6–l10 (`analysis/E16_PLAYTEST.md`) i QA użytkownika. Reguły mowy obowiązują też przy generowaniu wersji produkcyjnej.

### D103 · 2026-11-14 · E16: ikony, podglądy z kodu gry i łup w luce
**Decyzja:**
- Ikona plusa na kości (`TERM_ADVANTAGE`) czytana jako „potencjał”, nazwą z glosariusza gry. Ikona kosztu w akcjach (`TERM_ACTIONS`) czytana jako „akcja”. Obie odmieniają się jak inne ikony; koszt przed dwukropkiem jest w mianowniku („jedna akcja: …”).
- Glify ikon bez linku glosariusza (np. obrażenia po luce `{1}`) czytamy tak samo jak ikony z linkiem.
- Jedna ikona zamieniana na drugą stoi w bierniku liczby pojedynczej („za każdy potencjał zamieniony na sukces”).
- Ikona ulepszenia po nazwie przedmiotu: przymiotnik „ulepszony”, „ulepszona”, „ulepszone” albo „ulepszeni” przed nazwą. Rodzaj wynika z pierwszego wyrazu nazwy. Dotyczy kafelka zdolności w oknie ataku i listy łupu.
- Podgląd obiektu wybierany w kodzie gry (`DEFAULT_EXPLORE_PREVIEW`) trafia do bazy jako komunikat questu.
- Luka z kluczem przedmiotu z łupu (`GiveTreasure._outputFirstKey`) dostaje nagrania nazw wszystkich przedmiotów aktu. W Q2 ta luka leży w komunikacie po pustym wierszu, który czyta narrator (D85), więc nazwy czyta narrator. Wybór „głosem Kehli” z QA nie ma tu zastosowania.
- Nowa paczka testowa `t1` dla Windows, bez wydania na GitHub.

**Uzasadnienie:** test w grze 2026-11-13/14, zrzuty l11–l12 (`analysis/E16_PLAYTEST.md`) i QA użytkownika 2026-11-14. Reguły obowiązują też przy generowaniu wersji produkcyjnej.

### D104 · 2026-11-14 · Dashboard stanu dialogów
**Decyzja:**
- `python -I -m lektor dashboard` składa stronę HTML ze stanem dialogów wszystkich wydań (`analysis/work/dashboard/index.html`). `--serve` albo `analysis/tools/dashboard.cmd` pokazuje ją pod `http://127.0.0.1:47811/` i liczy stan przy każdym odświeżeniu. `e14_run.sh` odświeża plik razem z `progress.md`.
- Każda misja główna i poboczna ma własny wiersz, a pozostałe treści są zebrane w kategorie (sceny, wydarzenia, podróże, miasto i mapa, wrogowie, przedmioty i zdolności, system i łup), rozwijane do grup.
- Miarą jest kwestia z bazy odniesienia, czyli wydania o najszerszej bazie. Kwestia jest gotowa w wydaniu, gdy wszystkie jej fragmenty są w `manifest.json`, a wygenerowana, gdy mają podejście i czekają na ocenę oraz `finalize`. Wartości luk liczymy osobno, po wartości.
- Wersja elementu to wydanie z największym pokryciem, a przy remisie starsze: w nim dialogi powstały, nowsze tylko je przejęły.
- Postęp przed `finalize` (2026-11-15): wydanie z podejściem z ostatnich 30 min ma baner „trwa generowanie”, a kafelek i komórki wydania pokazują udział kwestii wygenerowanych („w toku”). Fragment liczy się jako wygenerowany przy komplecie pierwszych podejść (bohaterowie: trzy).

**Uzasadnienie:** prośba użytkownika 2026-11-14: podgląd stanu w trakcie generowania i podstawa do decyzji o kolejnych wydaniach. Strona zawiera tytuły wydarzeń z gry, więc zostaje w `analysis/work/` (D75).

### D105 · 2026-11-14 · E16: okno wyzwania, przeczenie, wtrącenia w kwestii postaci, nazwy unikalnych wrogów
**Decyzja:**
- Okno „Wyzwanie ukończone” (`UIFeatsDialog`, panel wyboru nowego wyzwania) wchodzi do paczki t1. Plugin 0.4.4 zgłasza je jako zdarzenie `feat` z tekstem nagrody. Companion czyta tylko nagłówek (`UI_FEAT_COMPLETED`, przy wymianie `UI_FEAT_REPLACED`) i nagrodę jak listę łupu. Opisów wyzwań nie czytamy. Przełącznik: `nagrody`.
- Lista łupu zna też nazwy legend i towarzyszy (nagrody za wyzwania w akcie 2).
- Ikona po przeczonym czasowniku stoi w dopełniaczu („jeśli cel nie wyrzucił wzmocnienia”).
- Kwestia postaci z wtrąceniem narratora („– mamrocze Kehli, …”) dzieli się na głosy jak okno narratora: wtrącenie i polecenie gry po pustym wierszu czyta narrator.
- Wrogowie bez klucza `ENEMY_…_SING` (np. golem z Q2, bossowie z imieniem) mają nazwę w wartościach luk `EntityName` i na liście łupu. Gra wstawia ją m.in. w polecenie „Usuń: …” po łupie.
- Nowa paczka testowa t1 dla Windows (plugin 0.4.4), bez wydania na GitHub.

**Uzasadnienie:** trzecia sesja testu t1 (slot 4, 2026-11-14), zrzuty l13–l15 i dzienniki (`analysis/E16_PLAYTEST.md`). QA użytkownika 2026-11-14: dodać okno wyzwania do t1, czytać tylko nagłówek i nagrodę, przebudować paczkę. Reguły obowiązują też przy generowaniu wersji produkcyjnej.

### D106 · 2026-11-14 · E16: zapowiedź ukończonego wyzwania
**Decyzja:**
- W chwili ukończenia wyzwania lektor od razu mówi „Wyzwanie ukończone!”, imię bohatera i nazwę wyzwania, żeby gracze nie przeoczyli nagrody czekającej w menu wyzwań. Okno wyzwania (D105) nadal czyta nagłówek i nagrodę po wejściu do menu.
- Plugin 0.4.5 śledzi listy ukończonych wyzwań w `FeatsController` i zgłasza zdarzenie `feat_done` z kluczem opisu wyzwania i kluczem imienia bohatera. Wyzwania z wczytanego zapisu nie są zgłaszane.
- Nazwa wyzwania to pogrubiona część opisu `FEAT_*_DESC`, tak jak w grze (`GetLocalizedFeatName`). Baza ma nagrania nazw 120 wyzwań i imion bohaterów (`@FEATS`). Przełącznik: `nagrody`.
- Nowa paczka testowa t1 dla Windows (plugin 0.4.5), bez wydania na GitHub.

**Uzasadnienie:** czwarta sesja testu t1 2026-11-14, zrzut l16: gra pokazuje tylko napis przy przycisku drużyny i znikające powiadomienie, a lektor odzywał się dopiero w menu wyzwań. Prośba użytkownika: zapowiedź od razu po ukończeniu.

### D107 · 2026-11-14 · E17: wersja produkcyjna m4 z regułami t1 w całej grze
**Decyzja:**
- Testy t1 są zakończone. Wersja produkcyjna to wydanie `m4`: zakres bazy `m3`, nagrania przejęte z t1, a także wybory i nieocenione podejścia OmniVoice z m3.
- Reguły t1 (D101–D106) obowiązują w całej grze. Narrator ma jedno tempo `SPEED_MAX` w całej grze.
- Głosy w oknach narratora pochodzą z ręcznego przeglądu wszystkich 915 okien spoza t1: `src/lektor/data/speakers_prod.json`, budowany przez `analysis/tools/speakers_freeze.py`.
- Mówców bez imienia grupujemy według misji i kontekstu. Każda postać ma własny głos, a typ wroga jeden głos. Głos z Ynfernaelu z t1 to Baelziffar.
- Głosy `nv_*` (99) powstają w modelu lokalnym OmniVoice, żeby nie usuwać profili z konta ElevenLabs (plan Creator ma 30 miejsc). 19 głosów z t1 zostaje, a 80 nowych ma profil postaci z kontekstu wszystkich jej kwestii (`omni` w `analysis/tools/voice_designs_prod.json`: płeć, wiek, wysokość, szept i własne zdanie w stylu postaci). Wybór ziarna robi automat (`analysis/tools/new_voices_prod.py`), bez odsłuchu.
- Opcje wyboru z półpauzą czyta narrator, jak w t1.
- Limit ElevenLabs dla m4 to 60 tys. kredytów, jak limit klucza API (`MAX_CREDITS` w `e14_run.sh`). 
- OmniVoice rusza od razu (2026-11-14 wieczorem, `ELEVEN=0`), ElevenLabs po odnowieniu limitu.

**Uzasadnienie:** QA użytkownika 2026-11-14 (tempo w całej grze, unikatowy głos każdej postaci bez imienia, opcje bez zmian, limit kredytów, wybór automatem). Mówcy bez imienia mieli najpierw dostać głosy ElevenLabs; po pytaniu o odtwarzalność profili użytkownik wybrał model lokalny z opisanymi profilami. Liczby i szacunek: `analysis/E17_PREP.md`.

### D108 · 2026-11-17 · E17: paczka m4 z aktem 1 na 2026-11-18 14:00
**Decyzja:**
- Wydanie m4 na 2026-11-18 14:00 obejmuje akt 1 i części wspólne, jak v0.3.0 (D96). Akt 2 dokończymy w następnym wydaniu.
- Stan przed zmianą:
  - generowanie całej gry skończone 2026-11-17 17:34: OmniVoice 13 784 podejścia, ElevenLabs 1168 fragmentów obsady za 48 279 kredytów;
  - pełna ocena Whisperem w fp16 (7,5 s na podejście) dla 19 248 podejść trwałaby ok. 39 h.
- Ocena i ponowne podejścia obejmują tylko akt 1 i części wspólne: `REL=m4 ELEVEN=1 ACTS="1 3" ASR_FP32=1 bash analysis/tools/e14_run.sh`. Do oceny jest 5027 podejść, Whisper w fp32 potrzebuje ok. 2,5 s na podejście. Rundy ponownych podejść obu silników idą jak w pełnym przebiegu.
- Wybory przejęte z t1 i m3 dla aktu 2 wchodzą do paczki. Fragmenty aktu 2 bez oceny czekają na następne wydanie.
- Wynik (2026-11-18 02:10):
  - trzy rundy `e14_run.sh` (215, 106 i 81 fragmentów, ElevenLabs 89 kredytów) i trzy rundy `extra_retakes.py` (71, 65 i 60 fragmentów OmniVoice);
  - pokrycie (`release_coverage.py --release m4`): 7818 z 7818 kwestii aktu 1 i części wspólnych z pełnym audio;
  - automat odrzuca 108 z 11 839 fragmentów, paczka bierze dla nich najlepsze podejście (`analysis/E17_AUDIO.md`);
  - replay sześciu dzienników z 2026-11-11 do 2026-11-14: każde okno do czytania ma audio (`coverage_readable` 1,0);
  - paczki Windows (1,90 GB) i Mac (1,92 GB), commit 1597498.

**Uzasadnienie:** prośba użytkownika 2026-11-17: paczka jest potrzebna na następny dzień o 14:00. W tym terminie mieści się pełna ocena Whisperem aktu 1, a całej gry już nie.

### D109 · 2026-11-18 · E17: zmiany obsady po odsłuchu m4 i wymowa „Warrick”
**Decyzja:**
- Odsłuch zestawienia `m4_cast` wskazał 27 głosów do zmiany. Nowe głosy wybrał użytkownik w odsłuchu kandydatów (`analysis/tools/recast_m4.py`, `docs/CASTING.md`):
  - ElevenLabs: nowe profile Laurel, L'trand i Ducard (Ducard z akcentem japońskim). Stare profile usunięte z konta za zgodą użytkownika. Znacznik `D109` w `direction.ELEVEN_RECAST` wchodzi do klucza fragmentu, więc ElevenLabs czyta kwestie tych postaci od nowa w całej grze (191 fragmentów, ok. 6,8 tys. kredytów);
  - OmniVoice: 18 mówców `nv_*` dostało nowe referencje. Cztery zostały bez zmian (`nv_q11_pacjentka`, `nv_q10_jezdziec`, `nv_bandyta`, `nv_q3_herszt`), bo żaden kandydat nie był lepszy. Kandydaci powstają tylko w OmniVoice (instruct, ziarno i obróbka), bez wzorów z ElevenLabs.
- Imię „Warrick” model czyta „Łorik” z odmianą (`normalize.PHONETIC`, jak „Kehli” w D70). Okno gry zostaje bez zmian.
- `nv_q11_uzdrowiciel` dostał nowe podejście, bo pierwsze zlało „porcja tynktury” w jedno słowo.
- Paczka m4 z aktem 1 i częściami wspólnymi zostaje w zakresie D108, termin 2026-11-18 16:30. Przebieg: `REL=m4 ELEVEN=1 ACTS="1 3" ASR_FP32=1 ROUNDS=2 bash analysis/tools/e14_run.sh`.
- Wynik (2026-11-18 15:20):
  - ElevenLabs: 191 fragmentów nowych profili i ponowne podejścia za 6908 kredytów (licznik projektu 55 983 z limitu 60 tys.); OmniVoice: 76 fragmentów nowych głosów, dwie rundy ponownych podejść (10 i 5 fragmentów);
  - pokrycie (`release_coverage.py --release m4`): 7818 z 7818 kwestii aktu 1 i części wspólnych z pełnym audio; automat odrzuca 4 fragmenty nowych głosów (Laurel 2, Ducard 1, `nv_fof_kapitan` 1), paczka bierze dla nich najlepsze podejście;
  - nowe podejście `nv_q11_uzdrowiciel` wybrane automatem (CER 0);
  - paczki Windows (1,90 GB) i Mac (1,92 GB); paczkę Windows użytkownik sprawdził w grze.
- Wydanie v0.4.0 (pre-release, 2026-11-18): https://github.com/wiQ1999/descent-lektor-pl/releases/tag/v0.4.0, paczki z commitu 338760a. Paczki Mac tej wersji nie testowaliśmy jeszcze w grze.

**Uzasadnienie:** uwagi użytkownika z odsłuchu (2026-11-18) i QA: nowe profile ElevenLabs tylko wtedy, gdy ponowne czytanie ich kwestii mieści się w limicie 60 tys. kredytów (stan przed przebiegiem 49 125), mówcy bez imienia tylko w OmniVoice.

### D110 · 2026-11-19 · E18: nakładka lektora w grze
**Decyzja:**
- W trakcie gry gracz steruje lektorem bez wychodzenia z gry: skróty klawiszowe, przycisk „PL” na dolnym pasku z menu lektora i zgłoszenia błędów.
- Skróty z Ctrl, bo gra przy wciśniętym Ctrl nie rusza kamerą: tempo Ctrl + + / Ctrl + - (też na klawiaturze numerycznej), wycisz Ctrl+M, powtórz ostatnią kwestię Ctrl+R, utnij bieżącą Ctrl+S, zgłoś błąd Ctrl+B, menu Ctrl+L. Skróty zmienia sekcja `[skroty]` w `ustawienia.toml`. Pominięcia kwestii nie ma; jest ucięcie bieżącej.
- Tempo lektora 0,8–1,6× (krok 0,1) liczy companion przy starcie kwestii (WSOLA w numpy, bez nowych bibliotek paczki), bez zmiany wysokości głosu.
- Przycisk „PL” i menu to kopia podmenu drużyny z gry (uGUI, bez skryptów gry): ten sam panel, przyciski, checkboxy z opcji gry i czcionka. Panel przylega do lewej krawędzi, sięga za „PL”, wysuwa się spod ekranu jak menu gry i zasłania zębatkę i drużynę. Przy otwartym menu gry „PL” chowa się pod krawędź ekranu.
- Menu: bieżąca kwestia z paskiem postępu, Powtórz / Utnij / Wycisz, tempo i głośność, 13 kategorii „Co czyta lektor” (checkbox w wierszu), 3 ostatnie kwestie z „Graj” i „Zgłoś”, „Zgłoś błąd”, lista skrótów i informacja o `ustawienia.toml`. Wyboru głośnika w menu nie ma (zostaje w pliku).
- Zmiany z menu i skrótów companion zapisuje od razu w `ustawienia.toml` z zachowaniem komentarzy; wyciszenie działa tylko do końca sesji.
- Zgłoszenie: zrzut ekranu bez menu, kategoria (cyfry 1–6) i kontekst w `zgloszenia/<data-godzina>/` paczki (`ekran.png`, `zgloszenie.json`: kwestia z kluczami, głosem i fragmentami, kolejka, historia 10 kwestii, ustawienia, ostatnie 60 s zdarzeń pluginu i companiona). Pakowania zgłoszeń do pliku nie ma.
- Plugin i companion rozmawiają w dwie strony po tym samym połączeniu TCP: plugin wysyła `control` i `report`, companion odsyła `state`.
- Próbę zrobiliśmy na branchu `feature/in-game-overlay` (paczka testowa Windows z v0.4.0, plugin 0.5.0); użytkownik sprawdził ją w grze 2026-11-19 w kilku rundach poprawek wyglądu. Na Macu nakładki jeszcze nie testowaliśmy.

**Uzasadnienie:** dotąd błędy lektora użytkownik zgłaszał zrzutami ekranu i dziennikami zbieranymi ręcznie, a tempa nie dało się zmienić w trakcie gry. Formę (skróty + menu na dolnym pasku), zakres poleceń i treść zgłoszenia ustalił QA 2026-11-19; wygląd menu użytkownik poprawiał według zrzutów z gry.

### D111 · 2026-11-19 · E19: instalacja i aktualizacja jedną komendą (Windows, próba lokalna)
**Decyzja:**
- Zamiast zipa do rozpakowania i ręcznych kroków: starter `instaluj-win.ps1` uruchamiany w PowerShell przez `irm …/releases/latest/download/instaluj-win.ps1 | iex`. Ta sama komenda instaluje i aktualizuje.
- Lektor ląduje w stałym folderze `%USERPROFILE%\Descent-Lektor-PL`. Instalator rozpoznaje instalację po `stan\pakiet.json` (manifest zainstalowanej wersji); wcześniejszych wersji paczki nie obsługuje.
- Wydanie ma manifest `lektor-win.json` i części (`lektor bundle --parts`, `src/lektor/parts.py`): `python`, `program` i warstwy `audio` (nowe i zmienione pliki, zipy do 1 GiB). Nazwa części to rodzaj i początek SHA-256 zipa, więc aktualizacja pobiera tylko zmienione części, a pliki usunięte z paczki kasuje.
- Aktualizacja zachowuje `ustawienia.toml` (scala wartości użytkownika z nowym plikiem domyślnym, `db` i `audio` zawsze z nowej wersji; kopia w `stan\`), `zgloszenia\`, `logs\` i stan włączenia lektora (`lektor.ps1 -Install -Upgrade`).
- Starter jest w ASCII i pobiera właściwy instalator `instalator-win.ps1` (UTF-8 z BOM) jako plik: `irm` dekoduje plik z wydania jako ISO-8859-1. Pobrania przez `curl.exe` nie dostają znacznika Mark-of-the-Web, więc nie ma okna SmartScreen ani rozpakowywania.
- Bez pliku `Aktualizuj` w paczce i bez informacji o nowej wersji w menu „PL”. Zip „wszystko w jednym” zostaje obok.
- Próba lokalna 2026-11-19 (serwer HTTP na 127.0.0.1, atrapa folderu gry, bez wydania): świeża instalacja 1,8 GB w 4 częściach; aktualizacja z 3 zmienionymi, 1 nowym i 2 usuniętymi plikami audio i zmianą programu pobrała 8 MB, zachowała ustawienia, zgłoszenia i wyłączonego lektora; ponowne uruchomienie mówi „aktualny”; pliki zgodne z paczką.

**Uzasadnienie:** znajomy zgłosił, że każda nowa wersja wymaga instrukcji (najbardziej na Macu). Z dwóch wariantów (inteligentny `Zainstaluj` w zipie albo instalacja jedną komendą z częściami) użytkownik wybrał drugi i próbę tylko na Windows, bez wypychania wydania.

**Ustalenia 2026-11-20:**
- Wydanie z instalatorem jest zwykłym wydaniem, nie prerelease: `releases/latest/download` pomija prerelease.
- Każde wydanie ma komplet: zipy jak dotąd oraz wszystkie części z `dist/online/`, skrypty instalacji i manifesty. Niezmienione części mają te same nazwy i sumy, więc instalator ich nie pobiera, choć leżą w nowym wydaniu. GitHub ogranicza plik wydania do 2 GiB i liczbę plików w wydaniu do 1000, bez limitu łącznego rozmiaru wydań i transferu.
- Przed pobraniem instalator szuka gry i czyta `doorstop_config.ini` w jej folderze (`target_assembly=<folder lektora>\plugin\LektorPL.Loader.dll`). Lektor z innego folderu: pytanie i odinstalowanie skryptem tamtego folderu albo przerwanie bez pobierania; inny loader modów: przerwanie bez pobierania.
- Test użytkownika w grze 2026-11-20 (`docs/E19_WIN_TEST.md`, lokalny serwer zamiast GitHub): instalacja wersji 1, gra, „aktualny” i aktualizacja do wersji 2 (2 z 5 części, 7 MB, zachowane ustawienia, zgłoszenie i wyłączenie lektora) przebiegły jak w opisie. Pytania o starą paczkę nie było, bo jej pliki zostały wcześniej usunięte z gry ręcznie; ten przypadek sprawdzony na atrapie gry.
- Porządki w paczce: bez `skrypty/pliki.sha256` (nic go nie sprawdzało; części mają sumy w manifeście), `lektor.ps1 -Quiet` bez końcowych wskazówek, gdy kończy instalator, instrukcja bez rad o przenoszeniu folderu i kopiowaniu zipa na Maca pendrive'em.
- Mac (2026-11-20): `curl -fsSL …/instaluj-mac.sh | bash`, folder `~/Descent-Lektor-PL`, stan w `stan/pakiet.txt`. Bash 3.2 z macOS nie ma parsera JSON, więc instalator czyta indeks tekstowy `lektor-mac.txt`. Części rozpakowuje `ditto` (polskie nazwy, prawa wykonywania z zipa), resztę robi `lektor.sh install --quiet [--upgrade]`. Pliki z curl nie dostają kwarantanny, więc Gatekeeper nie blokuje `.command`. Opcja uruchamiania w Steam zostaje między wersjami: instalator czyta ją z `localconfig.vdf` i prosi o wklejenie tylko przy pierwszej instalacji albo gdy wskazuje inny folder. Sprawdzone w Git Bash z atrapami, na Macu jeszcze nie.
- Części Windows i Maca leżą we wspólnym `dist/online/`: warstwy audio obu systemów są tymi samymi zipami, więc wydanie ma jedną ich kopię (ok. 1,8 GB mniej niż osobne zestawy).

### D112 · 2026-11-20 · E19: prostsza paczka po przeglądzie użytkownika
**Decyzja:**
- Bez skryptów `Ustawienia` (`.cmd` i `.command`): gracz otwiera `ustawienia.toml` w Notatniku albo TextEdit.
- Bez skryptów `Wyłącz lektora` i `Włącz lektora`: znikają `lektor.ps1 -Disable/-Enable`, `lektor.sh disable/enable`, plik `wylaczony` i zachowywanie wyłączenia przy aktualizacji. Do wyłączenia wystarcza `[plugin] autostart = false` w `ustawienia.toml`: lektor nie startuje, a plugin zostaje w grze. Instrukcja tego nie opisuje. W tabeli „Gdy coś nie działa” zamiast wyłączenia jest `Odinstaluj`.
- Instrukcja zostaje jednym plikiem w repozytorium. Bloki `<!-- win -->` i `<!-- mac -->` dotyczą jednego systemu, a paczka dostaje tylko swój system: ok. 130 zamiast 190 wierszy. Tabela skrótów jest wspólna; na Macu skróty używają klawisza Control.
- Części wspólne paczek (plugin, pakiet `lektor`, baza, audio, licencje, ustawienia) powstają raz w `dist/wspolne/`, a paczki `win` i `mac` mają je jako twarde dowiązania. Do nich dochodzą Doorstop, Python, skrypty systemu i instrukcja. `ustawienia.toml` jest kopią. Na dysku oszczędza to ok. 1,8 GB; dla gracza nic się nie zmienia.
- `UZNANIE_AUTORSTWA.md` zostaje obok `LICENSE.md`. Licencje OmniVoice (CC BY-NC), Higgs Audio v2, Doorstop (LGPL) i pakietów wymagają uznania autorstwa w paczce (D82).

**Uzasadnienie:** przegląd paczki Windows przez użytkownika i QA z 2026-11-20. Mniej plików w folderze lektora, a instrukcja w paczce jest krótsza.

### D113 · 2026-11-20 · Wydanie v1.0.0
**Decyzja:** pierwsze zwykłe wydanie (nie prerelease) z instalacją i aktualizacją jedną komendą ma numer 1.0.0 zamiast 0.5.0 (plugin, `Bootstrap.Version`, pola `<Version>` w csproj). Obejmuje akt 1 i części wspólne m4 (audio kompletne: 7818/7818 kwestii). Części budujemy z `--fresh` (jedna warstwa audio).

**Uzasadnienie:** prośba użytkownika z 2026-11-20. Wcześniejsze wydania v0.2.0–v0.4.0 były testowe (prerelease), a to wydanie jest pierwszym docelowym dla graczy.

### D114 · 2026-11-20 · E20: podsumowanie misji w oknie gry
**Decyzja:**
- Podsumowanie pokazujemy jako panel dodatku w oknie podsumowania misji gry (`UIQuestSummary`). Gra przechodzi dalej dopiero po jej przycisku „Dalej”; przycisku nie przechwytujemy.
- Pierwsza wersja ma tylko statystyki bieżącej misji z `SerializedQuestSummary`, których okno gry nie pokazuje: rundy, użycie klas broni (także broń unikatowa bohatera) i akcje według typu. Działa także wtedy, gdy dodatek doszedł w trakcie misji.
- Bez statystyk walki z `MessageCache`, bez danych kampanii z zapisu i bez własnej księgi sum od instalacji (możliwe później).
- Po ostatniej misji aktu (przejście do napisów, `OnEndGame`) nic nie dodajemy poza tym samym panelem w oknie gry.
- Narrator nie czyta podsumowania.
- Tylko dane, które gra zapisuje sama; plugin nie zbiera nic dodatkowo. Podział na bohaterów wynika z klas ich broni w zapisie.
- Elementy panelu (QA 2026-11-20):
  - kafelki: rundy, średni czas rundy, ataki, interakcje, złoto na rundę, poziom trudności;
  - ataki według broni: poziome słupki klas z atakami, malejąco, w kolorze bohatera, który tę broń nosi (runa osobno dla bohatera);
  - charakter misji: pasek proporcji walka / interakcje (akcji „ogólnych” gra nie liczy);
  - drużyna: tabela bohaterów (stan zdrowia, ataki z jego broni, ulubiona broń, ukończone wyzwania, przyrost postępu wyzwań). Każda z 12 zwykłych klas broni należy na stałe do jednego bohatera (`WeaponPartsModel.GetHero`), a bohater jest w drużynie raz, więc klasa wskazuje bohatera bez względu na ekwipunek. Runę może nosić każdy, ale gra liczy ją osobno dla bohatera (`UniqueWeaponClassUsage[indeks gracza]`). Wspólnej klasy więc nie ma (sprawdzone w kodzie gry 2026-11-21);
  - łup według rodzaju: przedmioty, materiały, przepisy, mikstury (mikstur okno gry nie pokazuje).
- Styl gry: tło, ramki i czcionki skopiowane z okien gry, jak przy menu „PL”.
  - Po podglądzie z 2026-11-21: panele boczne mają półprzezroczyste przyciemnione tło (plansza prześwituje) i ramkę panelu wroga, nagłówki ze złotym ornamentem, ikony walki i interakcji z HUD (z odwróconymi kolorami: białe z ciemną poświatą), ikony łupu i okrągłe portrety jak w oknie podsumowania. Nazwa broni stoi nad paskiem, łup jest listą z ikonami (z sumą złota), a teksty najpierw zmniejszają czcionkę, zamiast się urywać.
- Panel jest zawsze widoczny. Układ wynika z prefabu okna (`Panel_QuestSummary`): okno ma stały rozmiar 1250×920 jednostek, a łup przewija się w nim, więc wysokość nie zależy od łupu. Pod oknem zostaje ok. 50 jednostek, w prawym dolnym rogu ekranu jest „Dalej”. Dlatego:
  - po lewej stronie okna wykresy bohaterów (QA 2026-11-21): ataki (suma klas bohatera i runy; do 2026-11-21 „Ataki bohaterów”), wyzwania (przyrost postępu w misji, jak pasek w oknie gry, z liczbą ukończonych) i na końcu postawy. Ataki i wyzwania mają mały okrągły portret i imię nad paskiem, posortowane malejąco. Wykres ataków broni usunięty po teście z 2026-11-21 (dane zostają w dzienniku);
  - postawy (QA 2026-11-21): bieżące wartości dwóch postaw bohatera z zapisu (`SerializedPlayer.VirtueOneValue`/`VirtueTwoValue`, nazwy z `HeroModel.VirtueOneKey`/`VirtueTwoKey`, jak w oknie bohatera) na jednym pasku: portret, nazwa postawy 1 po lewej i postawy 2 po prawej (bez punktów), pasek rośnie od środka (50/50) w stronę przeważającej postawy o nadwyżkę jej udziału ponad połowę, znacznik równowagi na środku. Wybór w oknie postawy dodaje wagę do jednej z nich (`StoryVirtueChoiceNode`). Gra nie zapisuje, które wybory zapadły w misji, a plugin ich nie śledzi, więc panel pokazuje sam stan;
  - teksty wierszy mają jedną wielkość w całej sekcji: najmniejszą, jaką dobrało dopasowanie któregokolwiek z nich (`Section`). W postawach nazwy dzielą szerokość nad paskiem według swojej długości (QA 2026-11-21), żeby długa nazwa nie zmniejszała całej sekcji;
  - ustawienia (QA 2026-11-21): własna sekcja `[podsumowanie]` w `ustawienia.toml` z `statystyki = true` (i deweloperskim `podglad`), bo `[plugin]` opisuje start lektora. W grze checkbox „Statystyki na koniec misji” w menu lektora, ostatni na liście „Co czyta lektor” (po teście 2026-11-21; wcześniej w „Ustawieniach”): plugin wysyła `control` `statystyki`, companion zapisuje plik i odsyła `stats` w stanie, a panel zmienia się od razu. Wartość z pliku działa na start gry, zanim companion się połączy;
  - interakcji ani walki poszczególnych bohaterów w całej misji gra nie przechowuje: `ActionsPerformed` liczy całą drużynę, a ikony akcji nad portretami (`SavedActionIcons`, z bohaterem) gra czyści co rundę; dziennik misji (`.qlog`) nie notuje interakcji. Sekcji „Interakcje” i proporcji walki do interakcji na bohatera nie ma (sprawdzone 2026-11-21);
  - po prawej (kolejność z 2026-11-21): balans gry, przebieg misji (rundy, średni czas rundy, ataki, interakcje, złoto na rundę, jedna wartość pod drugą, bez tabliczek gry, każda z ikoną z atlasu UI gry: strzałki ruchu, wskaźnik czekania, walka, interakcja, monety; trudność usunięta po teście z 2026-11-21) i łup; balans gry ma legendę z ikonami i procentami nad paskiem walka/interakcje, nad „Dalej”. Wartości zerowe mają ten sam kolor co pozostałe; Sekcji „Drużyna” nie ma: stan zdrowia pokazuje okno gry na portretach;
  - wcześniejsze układy (kafelki w oknie pod „Czasem”, potem w lewym panelu, drużyna po prawej) zmieniły testy w grze z 2026-11-21;
  - zabitych wrogów gra nie zapisuje (ani łącznie, ani na bohatera), więc wykresu zabójstw nie ma; zamiast niego są ataki bohaterów;
  - płótno gry ma wysokość 1080 i szerokość zależną od proporcji ekranu (16:9: 1920, 16:10: 1728, MacBook Air: ok. 1660). Gdy na panele boczne zostaje mniej niż ok. 300 jednostek, plugin zmniejsza okno gry skalą (na MacBooku ok. 0,82).

### D115 · 2026-11-20 · E21: poprawki obsady po odsłuchu całej gry
**Decyzja:**
- Zestawienie `m4_cast` obejmuje całą grę: 144 głosy, akt 2 z podejść poza paczką, przyciętych i wyrównanych do −20 LUFS jak w `finalize`. Pierwsza wersja strony dawała próbki aktu 2 bez wyrównania (−24 do −28 LUFS), więc Ogrodniczka z A2Q8 i Czerwona Gwiazda, które miały tylko uwagę „za cichy”, wypadają z E21. Żołnierz z A2Q11 i Gorzae zostają z powodu jakości i robotycznego brzmienia.
- Odsłuch wskazał 62 głosy, po odjęciu dwóch powyżej 60. Prowadzimy je jak D109 w całej grze (etap E21 w `docs/PLAN.md`): nowe głosy i poprawki jakości przez kandydatów OmniVoice z odsłuchem, ponowne podejścia trzech fragmentów.
- Tempo narracji scen narratora (1508 fragmentów, dziś tempo naturalne) ma być 1,4 jak w oknach gry, a Vaerixa 1,2× obecnego (jego wolna referencja daje 10,7 zn./s wobec 14–15 u Brynn i Syrusa). Po odsłuchu próbek (2026-11-21) oba przez nowe generowanie OmniVoice, nie WSOLA: narracja scen z tempem 1,4 (ok. 14 zn./s jak okna), Vaerix z tempem fragmentu × 1,2 (ok. 13,5 zn./s). Automat nie miał uwag do 10 próbek (`analysis/tools/e21_samples.py`).
- Efekty na audio robimy własnym łańcuchem per głos w `finalize` (numpy/scipy, bez nowych pakietów): duch dla Kathryn i smoka-ducha z Q13, głos w głowie dla Baelziffara. Po dwóch rundach odsłuchu (2026-11-21) wybór w `direction.FX`: Kathryn i smok-duch widmo słabiej (`ghost_c2`: narastanie najwyżej 0,25 s przed słowem), Baelziffar z zaświatów słabiej (`ghost_b2`: warstwa 5 półtonów niżej, pogłos 1,6 s). Ogon efektu kończy się najwyżej 0,35 s po mowie z wyciszeniem. Żadna z siedmiu propozycji osobnego głosu w głowie nie pasowała. `finalize` buduje plik końcowy od nowa, gdy zmieni się efekt głosu (`fx` w manifeście). W kwestiach Baelziffara model źle wymawia „ocalić” i „najgłośniej” (3 fragmenty, ponowne podejścia w kroku 4).
- Runda 1 kandydatów OmniVoice (2026-11-21): przyjęte 17 głosów (`docs/CASTING.md`). Runda 2 dla pozostałych 33 (QA 2026-11-21):
  - tylko czyste projekty: referencja bez obróbki (rasp, growl, przesunięcie tonu, odszumianie), bo trzaski i chrypienie z odsłuchu pochodziły prawie tylko z niej; duchy dostają efekt w `finalize`;
  - wrogowie o tej samej nazwie mówią jednym głosem: sześciu męskich bandytów (`nv_bandyta`, `nv_a2q3_bandyta`, `nv_q3_bandyta_skrzynia`, `nv_q11_zbir`, `nv_q3_herszt`, `nv_q11_bandyta_nekromanta`) dostaje jeden głos wybrany z istniejących, banitka osobno w kolejnej rundzie; pozostałe typy wrogów do sprawdzenia;
  - Gilliam: projekt OmniVoice z opisu postaci zamiast odszumionego klonu z dubbingu;
  - fae: skrzeczący, złośliwy chochlik, dorosły, wysoki, bez dziecięcej barwy (portret typu wroga: stado kłapiących stworów).
- Runda 2 (2026-11-22): przyjęte 21 głosów i wspólne głosy grup (bandyci: obecny głos `nv_q11_bandyta_nekromanta`, smocze hybrydy: obecny głos `nv_q13_hybryda`). Runda 3 (QA 2026-11-22):
  - kobieta w grupie wrogów brzmi jak kobieca wersja głosu grupy: banitka (bandyci) i łowczyni (hybrydy), do wyboru obecny głos, klon głosu grupy z opisem kobiecym albo nowy profil kobiecy o podobnej barwie; Zerai i kowalka to osobne postacie;
  - Eurth Kel'yr z opisem z danych gry (mini-boss typu siostra krwi, chichocze, kpi);
  - Levirax: starsza, potężna smoczyca, wolniej; żołnierz z karczmy: zmęczony, podpity weteran; wysłannik nekromanty i stronnik barona: nowe głosy od zera.
- Runda 3 (2026-11-22): przyjęci żołnierz z karczmy i wysłannik (B); banitka i łowczyni zostają przy obecnych głosach. Pomyłka żołnierza w próbce kwestii z gry była jednorazowa (trzy kolejne podejścia czytają poprawnie), ale produkcja użyje tego samego ziarna, a CER 0,025 mieści się w progu, więc ten fragment (`8f0b82e38dee6729`) dostaje wymuszone ponowne podejście w kroku 4. Runda 4 (QA 2026-11-22):
  - Levirax i Eurth: kolejny profil (nowe zdanie w stylu postaci) i więcej próbek, pięć kandydatur najdalej od odrzuconych;
  - stronnik barona: obecny profil z nowymi ziarnami, pięć kandydatur najbliżej obecnej barwy;
  - wysłannik: profil B z wrogim, wyniosłym zdaniem, wolniej, nowe ziarna.
- Runda 4 (2026-11-22): przyjęci Eurth (B) i wysłannik (C). Runda 5 według uwag z odsłuchu:
  - Levirax: klon głosu narratora po zmianie płci, dostosowany do opisu (starsza, potężna smoczyca: niższe F0 i mniejsze przesunięcie formantów niż u banitki, wolniej), cztery warianty;
  - stronnik barona: kandydaci z kolejnych rund brzmieli podobnie, więc są wyraźnie inne opisy, odległe ziarna i nowe zdanie referencji.
  - Klon referencji narratora po zmianie płci ma w kwestiach z gry wysokość zależną od ziarna (od 60 do 360 Hz). Dlatego strona ma też zwykły klon narratora ze zmianą płci na gotowym nagraniu, który daje stałą wysokość. Jeśli ta odmiana zostanie wybrana, wejdzie jako efekt w `finalize` (`direction.FX`), a nie jako referencja.
- Runda 5 (2026-11-23): przyjęty stronnik barona (A). Levirax brzmiała jak przez megafon z echem, co daje wokoder fazowy przy przesunięciu formantów. Runda 6: nowe ziarna i zmiana płci jednym przejściem PSOLA ze ściśniętymi ziarnami.
- Runda 6 (2026-11-23): Levirax za bardzo przerywała (znaczniki okresów skakały między szczytami). Runda 7: znaczniki po korelacji, formanty przez przyspieszenie nagrania, każda próbka na innym ziarnie.
- Runda 7 (2026-11-23): Levirax za bardzo piskliwa, próbki podobne. Runda 8: sześć wariantów od 150 do 195 Hz z formantami od +1 do +2,5.
- Runda 8 (2026-11-23): Levirax za wysoka. Runda 9: trzy profile (narrator 130–145 Hz, Brynn obniżona do 145–175 Hz, połączona referencja narratora i Brynn).
- Runda 9 (2026-11-24): wszystkie głosy Levirax zbyt piskliwe i robotyczne, klon zmieniony na kobiecy odpada. Runda 10: pięć nowych profili OmniVoice bez klonu (wiek, wysokość, akcent, tempo i zdanie w stylu postaci).
- Runda 10 (2026-11-24): profile Levirax zbyt delikatne, mało chropowate, bez wężowej wymowy. Runda 11: pięć profili z chrypą w referencji, w dwóch wężowa wymowa (nowy efekt `serpent_a`/`serpent_b` w `lektor.effects`).
- Runda 11 (2026-11-24): najlepsza żmija A, bez efektu syku na kwestii z gry. Runda 12: pięć wariantów tego samego projektu, bardziej chropowatych (chrypa 0,55 i 0,8) albo niższych (o 2–3 półtony, w jednym pomruk oktawę niżej).
- Runda 12 (2026-11-24): pasuje żmija E (3 półtony niżej, ciemniej), ale za mało mroczna i gorsza jakość. Runda 13: przyciemnienie bez wokodera fazowego (`deepen`), 115–135 Hz z formantami niżej o 3–5 półtonów, przytłumiona góra albo mocniejsza chrypa.
- Levirax to ważna postać (główna przeciwniczka aktu 2), więc obok OmniVoice próbujemy projektu głosu ElevenLabs (2026-11-24): 2 opisy × 3 podglądy, ok. 230 kr. Licznik konta (59 712 / 160 711) obejmuje też zużycie spoza projektu. Klucz projektu ma limit 60 tys., a log projektu w okresie do 2026-12-15 podaje 55 983 kr., czyli zostaje ok. 4 tys. API nie podaje zużycia samego klucza.
- Levirax w ElevenLabs, runda 3 (2026-11-24): głos L z rundy 2 zapisany na koncie (`Lektor PL - levirax l`, `FcGRaGTdqjgS5L4Rbh1J`). Próbki `eleven_v4` ze znacznikami wdechu, ich obniżone wersje z basem i dwa nowe opisy na bazie L, razem ok. 395 kr.
- Levirax w ElevenLabs, runda 5 (2026-11-24): podgląd L z rundy 4 zapisany na koncie (`Lektor PL - levirax r4l`, `FwpJ2WFWAXrEiKfu40Z7`, drugie miejsce na głos Levirax). Trzy próbki `eleven_v4` z wdechami jak E z rundy 3 i lokalne wersje z basem, ok. 190 kr.
- Levirax: wybór E z rundy 3 ElevenLabs (2026-11-24). Głos L z rundy 2 (`FcGRaGTdqjgS5L4Rbh1J`), sposób czytania w `direction.ELEVEN_STYLE` (ustawienia, tempo 0,75, znaczniki wdechu tylko w tekście dla API), efekt `dragon_e` (resample i PSOLA bez wokodera, bas +6 dB). Profile OmniVoice Levirax z rund 7–13 odpadają. 31 fragmentów m4 to 4235 znaków ze znacznikami, ok. 1,9 tys. kr.
- Levirax: zmianę głosu robimy przy kolejnych pracach z generowaniem głosów (QA 2026-11-24), bo postać ma już głos (klon dubbingu OmniVoice w 6 fragmentach aktu 1), a resztę kwestii ma w akcie 2. Do tego czasu wybór czeka w `direction.RECAST_LATER`; włączenie to wpis do `ELEVEN_RECAST` i `FX`. Głos testowy `Lektor PL - levirax r4l` usunięty z konta, `Lektor PL - levirax l` zostaje (obsada).
- Porządki po ustaleniu obsady (QA 2026-11-24): trwale usunięte audio i strony odsłuchu w `analysis/work/compare/` (e11, e14, e21_recast, e21_probki, m4_recast, prod, t1, nakladka_tempo) i `analysis/work/elevenlabs/audio/` (e11, e21_levirax, luźne mp3). Zostają: referencje barwy oceny ElevenLabs (`elevenlabs/audio/e11r2`, `e14`, `m4_recast`), pliki JSON (wybory, opisy, kopie `refs` sprzed `adopt`), zestawienie `compare/m4_cast` (krok 6) i źródło głosu Levirax `elevenlabs/audio/e21_levirax/wybor_E/` (podgląd L z rundy 2, próbka t2 i jej wersja z efektem). Strony starszych rund nie działają; wybory i liczby są w `docs/CASTING.md`.
- Głosy ElevenLabs zostają bez zmian do odnowienia limitu 2026-12-15 (licznik okresu 55 983 z 60 tys.). Potem nowe profile Laurel i L'trand oraz chropowatsza Veta (ok. 16,7 tys. znaków, ok. 7,5 tys. kredytów).

**Uzasadnienie:** QA 2026-11-20 po odsłuchu zestawienia. Zmiany w ElevenLabs nie mieszczą się w limicie bieżącego okresu.

### D116 · 2026-11-25 · E21: generowanie całej gry po zmianach obsady
**Decyzja:**
- Kompletny akt 1, w tym Levirax w nowym głosie ElevenLabs (6 fragmentów Q10). Głos zastępczy `levirax_e` w grupach `a1_` (`direction.RECAST_PART`, `part_voice`) ma silnik, styl i efekt wyboru z `RECAST_LATER`.
- W akcie 2 Levirax i pozostałe głosy ElevenLabs zostają bez zmian. Uzupełniamy tylko braki, czyli ponowne podejścia po ocenie, w limicie klucza API (ok. 2,2 tys. kredytów). Nowe profile ElevenLabs wybrane do poprawy (Levirax, Laurel, L'trand, Veta) generujemy w akcie 2 po odnowieniu limitu 2026-12-15.
- Tempo z D115 jest w budowie bazy m4: narracja scen narratora `SCENE_SPEED` 1,4, Vaerix `VOICE_SPEED` 1,2× (`direction.TEMPO_E21`). Zmiana daje 2143 nowe fragmenty (ok. 309 tys. znaków podejść).
- Fragmenty z błędem w odsłuchu (krok 4) mają podejścia w `audio/m4/rejected.json`. `select` daje im uwagę `odsluch`, więc wybiera inne podejście i zleca ponowne w zwykłych rundach.
- Przebieg: generowanie, ocena Whisperem fp32 całej gry, trzy rundy i rundy dodatkowe ponownych podejść, `finalize`. Po komplecie bez uwag automatu scalenie z `main` i wydanie.

**Wynik (2026-11-27):**
- Pokrycie całej gry: 13 925 z 13 925 kwestii z pełnym audio (`release_coverage.py --acts 1 2 3`).
- Generowanie: 3915 podejść OmniVoice (ok. 15,5 h GPU) i 6 podejść ElevenLabs Levirax (341 kr.). Ocena Whisperem fp32: 15 214 podejść (ok. 12 h).
- Trzy rundy (306, 135, 88 fragmentów) i dwie rundy dodatkowe (126, 114). ElevenLabs wydał na ponowne podejścia ok. 1,65 tys. kredytów, a budżet (2 tys.) zatrzymał ostatnie podejście.
- Siedem fragmentów z kroku 4 i sześć kwestii Levirax ma podejścia bez uwag automatu.
- Automat odrzuca 152 fragmenty: 46 przejętych z t1 i m3 (wydanych w v1.0.0) i 106 z m4. Prawie wszystkie to imiona i nazwy zapisane przez Whisper inaczej (Navoth, Fuks, Kathryn, Rhynn, Xenith) albo wtrącenia („Hrm”, „Hmm”), które Whisper pomija. Uwaga „koncowka” wynika wtedy z innego ostatniego słowa, a mowa jest pełna.
- Cztery fragmenty gubiły słowo we wszystkich podejściach. Wolniejsze tempo naprawiło trzy z nich: „Mówi Laurel.”, „go złapie!” i „(Postęp”.
- Zostają drobne wady, których kolejne podejścia nie usuwają:
  - Vaerix w jednej kwestii aktu 2 bez okrzyku „Zaraz!” (wybrane podejście z imieniem);
  - jednoliterowy fragment „z” w akcie 2 bez dźwięku;
  - trzy liczniki „(0/N żołnierzy)” w akcie 2 czytane bez „zero na”.

**Uzasadnienie:** Polecenie użytkownika 2026-11-25. Kontrola przed generowaniem: przebudowa bazy nie zmieniła liczby kwestii (13 939) ani segmentów, a poza nowymi fragmentami E21 każdy fragment ma podejście.

### D117 · 2026-11-27 · Wydanie v1.1.0 bez zipów do ręcznej instalacji
**Decyzja:** Wydanie v1.1.0 (cała gra, plugin 1.1.0, commit `9878e3e`) ma tylko instalację komendą: skrypty instalacji, manifesty i wszystkie części z `dist/online/`. Zipy `Descent-Lektor-PL-win.zip` i `-mac.zip` nie wchodzą do wydania.

**Uzasadnienie:** Z audio całej gry każdy zip ma ok. 3,4 GB, a GitHub przyjmuje plik wydania do 2 GiB (D111). Największa część online ma ok. 1,07 GB. Instalator nie zmienił się od v1.0.0. Gracze v1.0.0 pobierają nowe warstwy audio i program, a warstwy audio z v1.0.0 mają te same nazwy i sumy. Ręczna paczka podzielona na pliki do 2 GiB czeka na decyzję użytkownika.

### D118 · 2026-11-27 · Audio paczki w Opus 96 kb/s, wydanie v1.1.1
**Decyzja:**
- Audio paczki przechodzi z FLAC na Ogg Opus 96 kb/s (libsndfile `compression_level` 0,645, mono 24 kHz).
- Audio całej gry zajmie ok. 1,46 GB zamiast 3,38 GB, a zip na system ok. 1,55 GB. Wraca jeden zip do ręcznej instalacji na system, obok części dla komendy.
- Zmiana idzie w osobnym wydaniu v1.1.1. Wydanie robimy dopiero po zatwierdzeniu przez użytkownika.

**Uzasadnienie:**
- Odsłuch 2026-11-27 (`analysis/tools/opus_samples.py`, 25 fragmentów z różnych głosów): w rundzie 1 użytkownik nie usłyszał różnicy między FLAC a Opus 24, 32 i 48 kb/s.
- Wybraliśmy najwyższą przepływność, przy której zip mieści się w limicie GitHub 2 GiB z zapasem na nowe głosy aktu 2.
- soundfile 0.14.0 w paczkach Windows i Maca (libsndfile 1.2.2) dekoduje Opus.
- Najdłuższy fragment (31 s) dekoduje się w ok. 40 ms.

**Wynik (2026-11-27):**
- Zip Windows ma 1,39 GB, zip Mac 1,41 GB. Audio dla komendy to dwie części (1,08 GB i 0,28 GB), Python i program się nie zmieniły.
- Dwa fragmenty ciszy (`cisza`, zero próbek) dawały nieczytelny plik Opus. `copy_data` zapisuje w nich jedną próbkę ciszy.
- Python z paczki odczytuje wszystkie 19 428 nagrań, najdłuższy odczyt trwa 83 ms.
- Companion odtworzył zapis sesji t1 (36 okien, pełne audio) przez kartę dźwiękową z opóźnieniem wyjścia ok. 0,11 s.
- Na Windows aktualizacja z v1.1.0 (z GitHub) i świeża instalacja dają pliki identyczne z paczką. Aktualizacja pobiera 1,3 GB i usuwa nagrania FLAC.
- Instalatora Maca nie zmienialiśmy, a jego libsndfile ma dekoder Opus. Testu na Macu nie było.

### D119 · 2026-12-04 · Limit klucza API ElevenLabs 80 tys. kredytów
**Decyzja:**
- Klucz API projektu ma limit 80 tys. kredytów na okres rozliczeniowy zamiast 60 tys. (D96, D107).
- Raport zużycia (`usage_report.py`, `/zuzycie`, `--summary`) podaje zużycie klucza z logu projektu wobec `common.KEY_LIMIT`.
- Domyślny `MAX_CREDITS` dla m4 w `e14_run.sh` to 80000.

**Uzasadnienie:**
- Użytkownik podniósł limit klucza w panelu ElevenLabs (2026-12-04).
- API nie podaje limitu ani zużycia klucza osobistego: `/v1/user` zwraca tylko limit konta (160 711), a `/v1/service-accounts` jest puste.
- W okresie do 2026-12-15 log projektu podaje 59 799 kredytów, więc na kluczu zostaje ok. 20,2 tys., a na koncie 94 585.
- Zmiana głosów zapisana na następne wydanie (Levirax w akcie 2, Laurel, L'trand, Veta) to wybór głosów i generowanie ok. 11–12,5 tys. kredytów. Mieści się w bieżącym okresie. Termin startu ustala użytkownik.

### D120 · 2026-12-05 · E22: nowe profile ElevenLabs Laurel, L'trand i Veta
**Decyzja:**
- Wybór głosów zaczynamy przed odnowieniem limitu (polecenie użytkownika 2026-12-04). Po trzy wyraźnie różne opisy na postać z portretu z gry (D41) i uwagi z odsłuchu (D115): Laurel dojrzalsza, bez dziecięcej barwy; L'trand jako czarnoskóra kobieta; Veta chropowatsza, jak orczyca.
- Każdy opis to jedno wywołanie MCP `text_to_voice` (3 podglądy) z najdłuższą kwestią postaci z bazy m4 jako tekstem podglądu. Szacunek 1983 kr. zatwierdzony w QA.
- Strona wyboru pokazuje obecne głosy Levirax (wybrany `levirax_e`), Laurel, L'trand i Veta po dwa fragmenty, kandydatów z oceną automatu i po jednym fragmencie każdego pozostałego głosu gry (140).
- Serwer MCP ElevenLabs łączył się za wolno: import pakietu trwa ok. 5,4 s, ciepły start 6,6 s, zimny ok. 22 s, a aplikacja czekała 30 s przy starcie sesji razem z innymi serwerami. `.claude/settings.json` ustawia `MCP_TIMEOUT` na 90 s. Kompilacja bajtkodu (`uvx --compile-bytecode`) nie skróciła startu.

**Wynik (2026-12-05):** 27 podglądów za 1983 kr. (log hooka). Automat: CER 0–0,021, bez uciętych końcówek; F0 Laurel 184–234 Hz, L'trand 182–276 Hz, Veta 135–246 Hz.
- Wybór z odsłuchu: Laurel C3, L'trand B3, Veta B1. Stare profile (`Lektor PL - Laurel D109`, `Ltrand D109`, `Veta E14`) trwale usunięte z konta za zgodą użytkownika, nowe zapisane jako `Lektor PL - <postać> E22` (`voice_id` równy identyfikatorowi podglądu). `direction.ELEVEN_RECAST` ma je ze znacznikiem `D120`, więc kwestie tych postaci dostaną nowe id fragmentów przy budowie bazy. Referencją barwy dla automatu jest wybrany podgląd (`eleven.REF_DIR_E22`).
- Levirax: głos ElevenLabs z E21 nie pasuje, do smoka bardziej pasuje obecny głos Delphyndry. Runda 2: po dwa nowe opisy ElevenLabs dla Leviraxa i Delphyndry (`voice_designs_e22_r2.json`, 12 podglądów za 854 kr.), bez efektu `dragon_e`. Obecne głosy obu postaci zostają na koncie i w `refs.json` na wypadek powrotu, możliwa zamiana głosów między postaciami. Strona `analysis/work/compare/e22_recast/r2/index.html`.
- Runda 3 (2026-12-05): w odsłuchu rundy 2 najciekawiej brzmi stary głos Delphyndry. Stary głos zmierzony na audio paczki: mediana F0 86 Hz (64–195 Hz), ok. 12 znaków/s, mało pauz, ciemna barwa; głos Leviraxa z E21 ma 160 Hz, 8,3 znaku/s i dużo pauz. Po dwa opisy pod to brzmienie z efektami oddechu w opisie (`voice_designs_e22_r3.json`, litery c i d), 12 podglądów za 854 kr. Automat liczy też barwę wobec starego głosu Delphyndry: wszystkie podglądy rund 2–3 mają 0,61–0,78, a F0 projektów ElevenLabs schodzi poniżej 150 Hz tylko w 6 z 24. Strona `analysis/work/compare/e22_recast/r3/index.html`.
- Runda 4 (2026-12-05): żaden kandydat rund 2–3 nie pasuje. Bez efektów modyfikujących głos (polecenie użytkownika). Opisy bez fantastycznych słów, które dawały głos wysoki albo męski: aktorka dubbingowa o naturalnie bardzo niskim, zachrypniętym głosie albo bardzo stara kobieta (`voice_designs_e22_r4.json`, litery e i f), 12 podglądów za 854 kr. Najbliżej starego głosu Delphyndry jest Levirax F2 (barwa 0,82, najwyżej we wszystkich rundach, 155 Hz). Strona `analysis/work/compare/e22_recast/r4/index.html`.
- Zamiana głosów (2026-12-05, zatwierdzona po odsłuchu): Levirax dostaje stary głos Delphyndry, a Delphyndra profil Levirax F2.
  - Źródłem starego głosu Delphyndry jest polski dubbing Leviraxa: wycinek monologu z przerywnika w tempie 0,85, klon OmniVoice 3 półtony niżej z instrukcją „female” (D94). Strona ze źródłem: `analysis/work/compare/e22_recast/zrodlo/index.html`.
  - Levirax zostaje w OmniVoice lokalnie (wybór użytkownika zamiast klonu ElevenLabs: brzmienie bez zmian, 0 kr., nic nie trafia do ElevenLabs). `refs.json`: `levirax` to kopia referencji `delphyndra`, dawny klon dubbingu Leviraxa zostaje jako `levirax_dub`. Głos zastępczy `levirax_e` z D116 i styl E21 wycofane (`direction.RETIRED`), profil `FcGRaGTdqjgS5L4Rbh1J` zostaje na koncie. Levirax w całej grze (31 fragmentów, także akt 1) dostaje nowe id i generuje się w OmniVoice.
  - Delphyndra: podgląd F2 (`WAYosTB1zQn4EFKyeZbF`, opis f rundy 4 Leviraxa) zapisany jako `Lektor PL - Delphyndra E22`, wpis w `direction.ELEVEN_RECAST` ze znacznikiem `D120`. Konto ma 30/30 głosów; nieużywanych profili nie usuwaliśmy, bo nie było potrzeby.
  - Próbki przed zatwierdzeniem (runda 5, `analysis/work/compare/e22_recast/r5/index.html`): Levirax 3 kwestie × 2 ziarna w OmniVoice (CER 0, bez uciętych końcówek, F0 82–86 Hz, barwa wobec starej Delphyndry 0,95–0,97); Delphyndra 3 kwestie w eleven_v4 za 208 kr. (CER 0–0,008, bez uciętych końcówek, F0 120–166 Hz).
  - Pierwszy opis zamiany podał zły identyfikator podglądu F2: kolejność plików w `recast_e22.load_state` to sortowanie z wielkimi literami przed małymi. Podgląd sprawdzamy porównaniem plików ze strony.
- Lista poprawek na następne wydanie (2026-12-05, `docs/PLAN.md` E22 pkt 4–5): do wad z D116 dochodzą „Hrm” i głos kronikarza.
  - „Hrm” model czyta dosłownie. Dotyczy 35 fragmentów: Vaerix 34, Chance 1 (Galaden żadnego). Próbki OmniVoice głosem Vaeriksa: „Hmm.”, „Khm.” i znacznik `[dissatisfaction-hnn]` (jedno ziarno znacznika dało ciszę). Wybór: „Hmm.”, najpierw jako jeden wspólny fragment na głos (`analysis/work/compare/e22_recast/hrm/`).
  - `nv_a2q8_kronikarz` brzmi robotycznie (drżenie 0,3 i przesunięcie +1 z E21). Runda 14 `recast_e21.py`: 3 opisy OmniVoice bez obróbki × 3 ziarna, kandydaci 178–223 Hz bez wyboru; runda 15 na ziarnach 101–2969, kandydaci 155–177 Hz. Wszystkie 6 prawie identyczne (odsłuch).
  - Runda 16 (wybór użytkownika: OmniVoice, nie ElevenLabs): cztery kierunki (mruczący stary tenor, ciepły baryton gawędziarza, skrzekliwy staruszek, chrapliwy włóczęga) przez akcenty (brytyjski, indyjski, amerykański, rosyjski, australijski) i skrajne wysokości, bez obróbki. Na stronę przeszło 6 kandydatów (91–223 Hz). Gdyby kronikarz przeszedł do ElevenLabs, miejsce na koncie zwolni profil „levirax l” (zgoda użytkownika).
  - Wybór z odsłuchu: B z kierunku baryton (`male, elderly, low pitch, british accent`, ziarno 211). We wszystkich próbkach słowo „mógli” brzmiało „mohli”: to literówka w polskim tekście gry (`A2Q08_RECORDER_ESCAPE_CLUE`), którą `normalize.PHONETIC` zamienia na „mogli” (1 fragment). Próba klonu B na 11 kwestiach kronikarza: CER 0–0,008, bez uciętych końcówek, Whisper słyszy „mogli” (`analysis/work/compare/e21_recast/r16/proba_B/`). Referencja przyjęta do `refs.json`, dawna jako `nv_a2q8_kronikarz_e21`.
- Poprawki w kodzie (2026-12-05, wydanie m4):
  - `build.split_pieces` i `direction.SPLIT_RULES` wydzielają wtrącenia w osobne kawałki o stałym tempie, więc na głos powstaje jeden wspólny fragment. „Hrm” czytamy jako „Hmm.” (pytające „Hmm?”), co daje 4 fragmenty: Vaerix i Chance po „Hmm.” i „Hmm?”, zamiast 35 kwestii z „Hrm” czytanych dosłownie. „Zaraz!” na początku kwestii Vaeriksa idzie osobno w tempie 1,0.
  - Jednoliterowy przyimek albo spójnik przed luką liczbową (`{0} z {1}`, `{0} i {1}`) nie ma własnego fragmentu: czyta go wartość luki („z pięciu”), a companion w samym liczniku celu czyta też drugą lukę. Sam „z” dawał ciszę w 19 kwestiach Q8 aktu 2.
  - `normalize`: licznik z rzeczownikiem w nawiasie „(0/5 żołnierzy)” czytamy „(zero z pięciu żołnierzy)”, jak pozostałe liczniki.
  - Próbna budowa bazy m4: zmienia się 340 fragmentów (wcześniej podane 357 to błąd sumy), ElevenLabs Laurel 120, L'trand 25, Veta 51, Delphyndra 16 (18 371 znaków); OmniVoice Vaerix 40, Levirax 31, narrator 45, kronikarz 11, Chance 1.
- Generowanie (2026-12-06, zgoda użytkownika na ok. 9,5 tys. kr.): `REL=m4 ELEVEN=1 ASR_FP32=1 ROUNDS=3 MAX_CREDITS=68992 bash analysis/tools/e14_run.sh` (budżet 11,4 tys. kr. ponad dotychczasowe podejścia m4). Baza przed zmianą: `analysis/work/lektor/m4_przed_e22.sqlite`. Wszystkie wcześniejsze podejścia z bazy były ocenione, więc ocena objęła tylko nowe fragmenty.
  - Wynik: 340 fragmentów z wyborem, rundy ponownych podejść 16, 8 i 6 fragmentów, ElevenLabs 8386 kr. Pokrycie całej gry 13 925 z 13 925 kwestii. Automat zostawił uwagi przy 5 fragmentach (barwa nowych profili wobec podglądu, „z zero”, końcówka Vaeriksa z wielokropkiem).
  - Odsłuch 32 kwestii złożonych jak w grze: `analysis/work/compare/e22_recast/odsluch/index.html`.
- Poprawki po odsłuchu (2026-12-06):
  - Licznik „{a} z {b} rzeczownik” (`segment.mark_counters`): a w bierniku, b w dopełniaczu, w rodzaju rzeczownika („Znaleziono dwie z dwóch wskazówek”, „jedną z pięciu”, „z zera”). Rodzaj z `normalize.noun_gender` albo `segment.COUNTER_NOUNS`. Dotyczy 19 kwestii Q8 aktu 2.
  - Wartość luki nie powtarza słów, którymi kończy się tekst przed nią, gdy stoi po nich ta sama interpunkcja (`build.drop_repeat`): „Zadanie poboczne: {0}” z wartością „Zadanie poboczne: Nieudane.” czyta „Nieudane.”, a „Zakrwawiony {0}” z „Zakrwawiony bandyta” czyta „bandyta”. „Zaktualizowano zadanie: {0}” zostaje bez zmian. Przegląd całej gry: 10 kwestii z „Zadanie poboczne” i 1 z „Zakrwawiony”; pozostałe trafienia to nazwy po końcu zdania.
  - Kronikarz `A2Q08_RECORDER_INTERACT_SAFE`: zmienna `{0}` na początku to klucz kwestii `A2Q08_RECORDER_PREVIEW_SAFE`, którą companion odtwarza z własnym audio. W grze nie ma braku, brak dotyczył tylko strony odsłuchu.
  - Zmiana daje 23 nowe fragmenty narratora w OmniVoice.
  - Vaerix „…i zmarli są…” (dawny fragment `61f290f87115b52a`): końcówka ma być przeciągnięta i wyciszana. Bez obróbki gotowego audio (polecenie użytkownika). Odrzucone próbki: zapis „sąą…”, „sąąą…”, „są… ąą…”, znacznik OmniVoice `[sigh]`, osobne „są…” wolniej i ciszej, rozciąganie końcówki (`analysis/work/compare/e22_recast/vaerix_sa/`). Do OmniVoice zawsze trafiał znak „…” (U+2026); model go nie usuwa. Przeciągnięcie daje dopiero wolniejsze tempo: wybór t100_s14 (tekst bez zmian, tempo 1,0, ziarno 14). Reguła w `direction.SPLIT_RULES` (tempo 1/1,2 przed mnożnikiem Vaeriksa), próbka przejęta jako podejście 1 fragmentu `211aac420d9e0da8`, a `finalize` nie przycina ciszy fragmentów z `direction.NO_TRIM_TEXTS`.
  - Zapis „...” zamiast „…”: przy tempie 1,0 próbki Vaeriksa z trzema kropkami mają cichszą końcówkę (ok. −10 dB wobec −2 dB). „…” ma 1019 fragmentów OmniVoice (ok. 86 tys. znaków, ok. 4,5 h GPU). Próbki sześciu głosów w obu zapisach: `analysis/work/compare/e22_recast/kropki/index.html`, decyzja po odsłuchu.
  - Drugi odsłuch (2026-12-06): Syrus „…wydaje mi się, że…” urwany w obu zapisach; Chance „…rozprawić się z…” z „...” gubi „z” i przeciąga „się”, z „…” czyta poprawnie. Pierwszy szacunek kosztu zmiany zapisu był za niski: z oceną i rundami ponownych podejść wszystkie 1019 fragmentów to ok. 13,5 h (generowanie ok. 9 h, ocena ok. 2,2 h), samo 445 z wielokropkiem na końcu ok. 5,4 h.
  - Kontrola wielokropka (`evaluate`): dla kwestii zakończonej „…” albo „...” drugi przebieg Whispera ze znacznikami słów mierzy czas ostatniego słowa (`last_word_s`). Poniżej 0,25 s (`ELLIPSIS_MIN_S`) `select` daje uwagę „wielokropek” i zleca wolniejsze ponowne podejście, jak przy uciętej końcówce. Starsze podejścia sprawdza `analysis/tools/ellipsis_check.py` (dopisuje pomiar do `evals.jsonl`). Pomiar wybranych podejść m4 bez zapisu: 10 z 301 poniżej progu (OmniVoice 9: Syrus 2, Vaerix 2, Chance 2, narrator, Kehli, wysłannik; ElevenLabs 1: Drys).
  - Kontrola wielokropka, wersja 2 (2026-12-07, wzorem 34 wybrane podejścia ElevenLabs, które w odsłuchu brzmią wzorowo): ostatnie słowo trwa co najmniej 0,5 s, jest rozciągnięte (czas na literę wobec mediany pozostałych słów od 3 liter: najmniej 0,92, mediana 1,58), zwykle cichnie, a Whisper stawia po nim kropkę albo wielokropek. `evaluate.ellipsis_faults` daje uwagę „wielokropek” z jednego z powodów:
    - `urwane`: ostatnie słowo krótsze niż 0,25 s, niesłyszalne albo z dodatkowym słowem po nim;
    - `pospiech`: rozciągnięcie poniżej 0,95 (`ELLIPSIS_MIN_STRETCH`; próg podniesiony z 0,9 po odsłuchu narratora z 0,90);
    - `intonacja`: po ostatnim słowie Whisper stawia przecinek, nic albo pytajnik czy wykrzyknik, których tekst nie ma;
    - `glosniej`: druga połowa ostatniego słowa głośniejsza od pierwszej o ponad 3 dB;
    - `srodek`: wielokropek w środku kwestii, słowo przed nim rozciągnięte poniżej 0,9 (`ELLIPSIS_MID_MIN_STRETCH`). Whisper zamyka słowo dopiero na początku następnego, więc pauza wchodzi w rozciągnięcie. ElevenLabs: 2 z 51 poniżej progu, OmniVoice 13 ze 127 (próbka 140 kwestii).
    - Wysokość głosu (F0) ostatniego słowa nie odróżnia dobrych podejść od złych, więc nie jest regułą.
    - Imię zapisane przez Whispera inaczej niż w tekście nie daje już fałszywego „urwane”, a słowo urwane w tekście („niezn…”) liczy rozciągnięcie z liter tekstu.
    - Odsłuch użytkownika: wszystkie wskazane podejścia trafnie wykryte. Do ponownego podejścia także dwa, które przeszły kontrolę (Vaerix `f3752c17e584a6ad`, Kehli `9bcfc5a117cabe18`), a Brynn `66990c11e515256c` podejście 2 trafia do `rejected.json`.
  - OmniVoice nie ma znacznika pauzy (tylko `[laughter]`, `[sigh]` i kilka dźwięków), a „…” i „...” waży w szacunku długości nagrania pół litery. Próbki zapisu na 12 kwestiach (A: wielokropek na końcu, B: w środku, `analysis/work/compare/e22_recast/kropki_zakres/`): „[...]”, „…” z `[sigh]`, nagranie dłuższe o 0,5 s, „.....” i przeciągnięty wyraz („jaaa…”), po 3 ziarna z wyborem automatu. Odsłuch rundy 1: w A najlepsze są podejścia wybrane przez automat, w B wyniki mieszane.
  - Mowa postaci w wartościach luk (`build.value_lines`, `speakers_values.json`): błędny podział kwestii z wtrąceniem narratora (outlaw `04d651cf191eab97`) poprawiony zapisem `units`, który daje głos każdemu zdaniu, gdy gra nie oddzieliła mowy półpauzą. Przegląd całej gry: 69 kluczy. Postacie fabularnie te same co w obsadzie czytają istniejące głosy (Edgar `nv_edgar`, czaszka `nv_glos` i postacie z imieniem), a 15 nowych ról (Nazgesh, dwaj krasnoludowie z Q2, postacie wydarzeń w podróży aktów 1 i 2) dostaje casting OmniVoice z profili w `voice_designs_prod.json` (`groups: e22_values`). Polecenie użytkownika: „jeśli fabularnie to te same postaci to wykorzystaj istniejące głosy, jeśli nowe to trzeba wykonać casting nowych głosów”.
  - Wybór obsady (QA 2026-12-08): przyjęte wybory automatu `nv_nazgesh`, `nv_ta2_kurier_pryor`, `nv_ta2_elfka_aymhelin` oraz inne ziarna: `nv_ta_szlachcic` 23, `nv_ta_gnom_gniewny` 11, `nv_ta_gnomka` 11, `nv_ta2_gnomka_kupcowa` 11. Osiem głosów do zmiany (dwaj krasnoludowie z Q2, staruszka, stara elfka, weteran, jeździec, Strażnik Dziczy, żołnierz Harriet): runda 17 `recast_e21.py` (`voice_designs_e21_r17.json`), po 3 kierunki na postać przez wysokość, wiek i akcent, strona `analysis/work/compare/e21_recast/r17/glosy.html` z kwestiami z gry.
  - Obsada po rundach 17–19 (2026-12-08): krasnolud ranny B (słaby, brytyjski akcent), krasnolud z księgami C (zrzędliwy), elfka C (figlarna), weteran C (dobroduszny), jeździec C (służbowy), Strażnik Dziczy B (spokojny), żołnierz Harriet C (jasny) z tempem ×0,85, staruszka F z rundy 19 (`female, elderly, low pitch, russian accent`, chrypka 0,3 i drżenie 0,1 na referencji) z tempem ×0,85. Lista w `docs/CASTING.md`.
  - Ucięta końcowa samogłoska (odsłuch żołnierza: „Frest” zamiast „Frestu” we wszystkich tempach). Whisper dopisuje końcówkę z kontekstu, a długość ostatniego słowa jej nie odróżnia. Pomiar `evaluate.final_vowel` (końcowy odcinek o małej liczbie przejść przez zero, co najmniej 90 ms i nie ciszej niż mediana mowy −13 dB) wykrył 5 z 6 próbek żołnierza. Na całej grze oznacza jednak 918 z 8363 wybranych podejść, a odsłuch 24 z nich potwierdził 4 (3 jako mało zauważalne). Dlatego reguła nie zleca ponownych podejść: `select` przy tym samym CER woli podejście z wyraźną samogłoską (`vowel_cut`), a pomiar dopisuje `analysis/tools/end_vowel_check.py`.
  - Pomiar wielokropka wszystkich wybranych podejść OmniVoice (632 z oceną Whispera): 118 z uwagą (intonacja 60, środek 27, pośpiech 26, głośniej 25, urwane 7). Ponowne podejścia w obecnym zapisie „…”, najlepsze z kolejnych podejść (QA: zapis bez zmian w A i B, tylko kwestie z uwagą).
  - Incydent (2026-12-08): `new_voices_prod.py adopt` porównywał sha referencji z próbką w `compare/prod/scan`, a `design` w tej sesji wygenerował od nowa próbki wszystkich 95 profili. Przez to 46 głosów zmienionych w E21 i E22 dostało stare referencje z E17. Kopie kandydatów E21 (`scan/`) były już usunięte, ale OmniVoice jest powtarzalny bajt w bajt (ten sam opis, ziarno, tekst i długość). Wszystkie 46 referencji odtworzone z wpisów `scan.json` rund E21 i `m4_recast` (dwie z obróbką `recast_e21.process`, grupy wrogów jako kopie), sha zgodne z `refs.json` sprzed zmiany. Poprawka: `design`, `choose` i `adopt` pomijają głosy już w `refs.json`, ponowne przyjęcie tylko z nazwą (`adopt nv_x`).
  - Zgoda na koszt (QA 2026-12-07): ok. 148 fragmentów OmniVoice i 9 fragmentów ElevenLabs (ok. 250 kr.).
  - Generowanie (2026-12-08/09): ElevenLabs 9 fragmentów za 256 kr. (klucz API 73 194 z 80 000), OmniVoice z trzema rundami ponownych podejść. Pokrycie m4 pełne (7871 z 7871 kwestii). Wszystkie 15 nowych głosów mają audio (24 fragmenty).
  - Luka w kontroli wielokropka: `ellipsis_check --chosen` zmierzył tylko podejścia wybrane, więc starsze podejście bez pomiaru nie miało uwagi i `select` wybrał je zamiast nowego (55 z 69 oznaczonych fragmentów). Pomiar wszystkich 820 podejść OmniVoice: 118 z 455 dotąd niezmierzonych z uwagą. Po trzech kolejnych rundach (34, 24, 18 fragmentów) uwaga „wielokropek” została przy 40 fragmentach (najlepsze z podejść). Przed ponownymi podejściami mierzymy wszystkie podejścia (`docs/ODTWORZENIE.md`).
  - Odsłuch przed wydaniem (2026-12-09): jeździec `5663652a1ee5576d` ze złączonym „jak wiele” odrzucony (`rejected.json`). Za krótkie zawieszone zakończenie Kehli i narratora poprawiają reguły `direction.SPLIT_RULES` w tempie 1,0 i `NO_TRIM_TEXTS`: kwestia Kehli w całości, u narratora osobny fragment z ostatnim zdaniem (cytat zostaje w tempie 1,4). `select` przy tym samym CER woli podejście z mniejszą liczbą uwag kontroli wielokropka (9 wyborów zmienionych).
  - Sesja w grze z lokalną paczką (2026-12-10, Q7): nakładka i dialogi działają. Poprawki ze zgłoszenia i z replayu dziennika:
    - cel misji przed pierwszym odczytem licznika przychodzi z tekstem „(/2)” bez argumentów, więc narrator pomijał „zero”. Companion czyta wtedy zero w lukach liczbowych, także w liczniku zapisanym jako `RawText` (Q2) (`library.EMPTY_COUNTER`, `zero_counter`). Replay 17 sesji z gry (ok. 2700 okien) na bazie m4 ma potem jeden brak: cel z dziennika t1 z kluczem niepasującym do tekstu (`OBJECTIVE_01`);
    - obrony wrogów z misji (`ENEMY_Q7_XENITH_DEFEND`, smok, zły Brynn, zły Galaden) nie miały wartości luki przypomnienia o obronie, bo `scope` brał tylko `ENEMY_DEFEND_*`: 4 nowe fragmenty narratora;
    - punktor listy łupu („- Owijka…”) psuł rodzaj „ulepszony/-a/-e” (`normalize.UPGRADE_LEAD`), więc łup z ulepszonym przedmiotem był niepełny.
  - Opis zakresu m4 w `wersja.txt` paczki: cała gra (`bundle.SCOPES`).
  - `audio-report` pomija w czasie GPU podejścia przejęte ręcznie z próbek (Vaerix „są…”), które nie mają `gen_s`.
  - Wydanie v1.2.0 (QA 2026-12-10: numer v1.2.0, plugin bez zmian 1.1.1; zakończenie narratora `ad9d011ca3b3c122` w podejściu 3, pozostałe w `rejected.json`; wydanie bez ponownej sesji w grze). Paczki z commitu `7f97096`: 13 994 kwestii, 19 569 fragmentów. Gracze v1.1.1 pobierają ok. 60 MB (program i warstwa audio). Sprawdzone: świeża instalacja komendą z lokalnego serwera do folderu testowego z atrapą gry i odinstalowanie, aktualizacja instalacji użytkownika, sumy części obu manifestów, indeks Maca, `bash -n` instalatora Maca (bez zmian od v1.0.0).

### D121 · 2026-12-11 · E23: zgłoszenia z gry na prywatny kanał Discord
**Decyzja:**
- Zgłoszenie z nakładki (E18) companion wysyła webhookiem na prywatny kanał serwera Discord projektu (właściciel: użytkownik). Kopia zostaje w `zgloszenia/` jak dotąd.
- Odrzucone warianty:
  - GitHub Issues prosto z gry: token w publicznej paczce pozwala też edytować i zamykać issues, konto GitHub gracza wymaga logowania każdego gracza, a pośrednik w chmurze to dodatkowa infrastruktura;
  - Sentry, Supabase, Google Forms: dane u kolejnej firmy, brak zrzutu albo brak powiadomień;
  - zip do ręcznego wysłania: nie trafia od razu.
- Zgoda: okno zgody pojawia się przy zgłoszeniu, dopóki zgoda nie jest zapisana (QA 2026-12-11, zastępuje pierwotne „przy każdym zgłoszeniu”). Szczegóły w planie poniżej. Bez zgody i bez sieci zgłoszenie zostaje lokalnie.
- Wysyłamy tylko minimum potrzebne do poprawki (QA 2026-12-11): podstawę (kategoria, opis gracza, klucz kwestii, głos, id fragmentów, ustawienia lektora, wersja paczki, system) oraz zrzut ekranu, zdarzenia z ostatnich 60 s i historię z kolejką (same klucze i id). Teksty fragmentów nie wychodzą, bo odczytamy je lokalnie z bazy po id. Bez ścieżek z nazwą konta, nazwy komputera i innych identyfikatorów. Informację dla gracza (co, dokąd, jak długo, jak poprosić o usunięcie) dostaje `LICENSE.md` (D76).
- URL webhooka leży poza repo (`.env.discord.local`, ignorowany, wzór w śledzonym `.env.discord.local.example`), a `bundle` wpisuje go do paczki (QA 2026-12-11). Wyciek URL pozwala tylko pisać na kanał: wtedy nowy webhook i wydanie z nowym adresem (aktualizacja pobiera tylko zmienioną część).
- Kanał forum, osobny wątek na zgłoszenie (QA 2026-12-11). Kategoria stoi w nazwie wątku, bez tagów nadawanych z paczki, więc zmiana kategorii nie wymaga zmian na serwerze. Tagi stanu (np. nowe, poprawione) użytkownik nadaje ręcznie. Kanały forum są tylko na serwerach w trybie społeczności (dokumentacja Discorda).
- Odczyt zgłoszeń przez agenta później: bot z prawem odczytu kanału, własny skrypt albo MCP społeczności po QA (oficjalnego MCP Discorda do czatu nie ma).
- MCP dokumentacji Discorda (oficjalny, `https://docs.discord.com/mcp`, tylko odczyt) w `.mcp.json` jako `discord-docs`.
- Do sprawdzenia: warunki Discorda i przekazanie danych do USA.

**Test webhooka (2026-12-11, serwer i kanał założone przez użytkownika, URL w `.env.discord.local`):**
- Zgłoszenie próbne bez danych z gry (embed z kategorią, kluczem, głosem i wersją, zrzut zastępczy PNG w embedzie przez `attachment://`, `zgloszenie.json` jako załącznik): HTTP 200 w 1,6 s, `urllib` ze stdlib w `multipart/form-data` z `payload_json`.
- Limit załącznika: 19 MiB przechodzi (13 s), 21 MiB daje 413 (`40005`). Zgadza się z dokumentacją: 20 MiB na plik, 25 MiB na całe żądanie (`discord-docs`). Zrzut PNG mieści się bez zmniejszania.
- Limit tempa webhooka: 5 żądań w koszyku, odnowienie po ok. 1 s (nagłówki `x-ratelimit-*`). Companion czeka według `x-ratelimit-reset-after` i ponawia po 429.
- Certyfikaty: Python z paczki Windows (python-build-standalone 3.12.15, OpenSSL 3.5.9) łączy się z discord.com bez `certifi`. Domyślny `User-Agent` urllib dostaje 403 od Discorda, więc companion wysyła własny (`LektorPL (…, wersja)`). Mac do sprawdzenia: python-build-standalone na macOS nie czyta pęku kluczy systemu, więc pewnie potrzebne będzie `certifi`.

**Plan E23 (QA 2026-12-11, `docs/PLAN.md` E23):**
1. Serwer (robi użytkownik): tryb społeczności (wymaga kanału zasad i kanału aktualizacji), prywatny kanał forum `zgłoszenia` z tagami stanu, webhook na tym kanale i jego URL w `.env.discord.local`. Webhook kanału tekstowego z testu usuwamy.
2. Repo: `.env.discord.local.example` (wiersz `DISCORD_WEBHOOK_URL=`) i wyjątek w `.gitignore`.
3. Nakładka (plugin):
   - plansza kategorii 1–6 z opcjonalnym polem opisu (do ok. 300 znaków); gdy pole ma fokus, klawisze nie trafiają do gry ani do skrótów;
   - po zatwierdzeniu, jeśli `[zgloszenia] zgoda` nie jest `true`, okno zgody: co wysyłamy i dokąd, że wybór zapisuje się w pliku `ustawienia.toml` paczki (`[zgloszenia] zgoda`, tam można go zmienić), i tylko dwa przyciski: „Zgadzam się” i „Nie zgadzam się”;
   - zgoda zapisuje się w pliku i zgłoszenie wychodzi; niezgoda zapisuje zgłoszenie tylko lokalnie, a okno wraca przy następnym zgłoszeniu; przy zapisanej zgodzie okna nie ma;
   - ten sam przebieg dla „Zgłoś” z historii; komunikat po wszystkim: wysłane, zapisane lokalnie albo do wysłania później.
4. Companion:
   - zdarzenie `report` z polami `opis` i `wyslij`, lokalny `zgloszenie.json` pełny jak dotąd;
   - nowy moduł wysyłki z białą listą pól: kwestia, gra teraz, kolejka i historia jako klucze, głos i id fragmentów (bez `text` i ścieżek plików); zdarzenia z 60 s bez pól z tekstem gry, ze ścieżkami skróconymi do nazwy pliku;
   - wątek forum: nazwa „[kategoria] klucz · głos · początek opisu” (do 100 znaków), embed jak w teście, załączniki `ekran.png` i `zgloszenie.json`, `allowed_mentions` puste, żeby opis nie mógł oznaczać ludzi;
   - TLS zawsze przez `certifi` (ten sam tor na Windows i Macu), własny `User-Agent`, obsługa 429 według `x-ratelimit-reset-after`; zrzut ponad 19 MiB idzie jako JPEG;
   - kolejka: niewysłane zgłoszenia ze zgodą mają znacznik w swoim folderze i wychodzą przy następnym starcie companiona albo po udanej wysyłce, z limitem prób;
   - zgoda w `ustawienia.toml` przez istniejący zapis ustawień (`control`), stan zgody w `state` dla nakładki.
5. Paczka: `bundle` czyta `.env.discord.local` i zapisuje adres w pliku konfiguracyjnym paczki; bez pliku wysyłka jest wyłączona (paczki deweloperskie). `certifi` w `requirements.in`, ponowna kompilacja `requirements-win.txt` i `requirements-mac.txt` z sumami. Szablon `ustawienia.toml` z sekcją `[zgloszenia]`.
6. Dokumentacja: `LICENSE.md` (co, dokąd, jak długo, usunięcie na prośbę), odesłanie w `docs/INSTRUKCJA.md`, `docs/NAKLADKA_TEST.md`, `docs/ODTWORZENIE.md`, `CLAUDE.md`.
7. Sprawdzenia przed testem użytkownika:
   - pytest bez sieci: biała lista (brak tekstów gry, ścieżek i nazwy konta), multipart, nazwa wątku, 429, kolejka, zapis zgody;
   - `dotnet build`, replay sesji z gry ze zgłoszeniami bez wysyłki;
   - prawdziwe zgłoszenia na kanał forum z Pythona paczki Windows (`certifi`, wątek, załączniki, kolejka po odcięciu sieci);
   - paczka Maca: `certifi` w kołach dla `aarch64-apple-darwin`, ścieżka `certifi.where()` w rozpakowanej paczce, `bash -n` skryptów.
8. Test użytkownika: lokalnie na Windows i na Macu u znajomego (`docs/E23_ZGLOSZENIA_TEST.md`), potem wydanie v1.3.0 za zgodą.

**Sprawdzenia przed testem użytkownika (2026-12-11–13, kroki 2–7 w commicie `5d636c4`):**
- pytest 432 zaliczone; `dotnet build` Loader i BepInEx bez ostrzeżeń; replay sesji 2026-12-10 z pełnym pokryciem. Replay nie nadpisuje już zgłoszenia gracza (wcześniej `ev['dir']` z dziennika wskazywał prawdziwy folder).
- Czyszczenie prawdziwego zgłoszenia z 2026-12-10: bez katalogu domowego, nazwy konta i komputera; z tekstów okien, argumentów (`value`, a `as_key` niesie tłumaczenie klucza, więc wychodzi jako `true`/`false`) i nagród nie wychodzi nic. Zostają klucze, imiona postaci i nazwy scen Unity.
- Zrzut do wysyłki (QA 2026-12-14): plugin zamienia zrzut PNG na `ekran.jpg` do 1920 px szerokości (połowienie, JPEG 85, `ShotCopy`) i usuwa PNG, więc na dysku jest jeden zrzut (po teście w grze 2026-12-14); companion wysyła JPEG, a PNG tylko ze starszych zgłoszeń albo gdy zamiana się nie uda. Zrzut PNG z 1080p ma 1,4–3,6 MiB, z 4K ok. 4×, z 5K i 8K ponad limit 20 MiB Discorda. Bez kopii companion wysyła PNG do 19 MiB, a większego nie wysyła (uwaga w embedzie). Pełny PNG zostaje lokalnie.
- Test w grze (2026-12-14, Windows, użytkownik): zgłoszenie bez zgody tylko lokalnie, zgoda zapisana w `ustawienia.toml`, dwa wątki na forum (1,5 i 2,6 s), kolejne zgłoszenie bez pytania. Test Maca pomijamy (QA 2026-12-14): wydanie po teście lokalnym.
- Adres webhooka zostaje w paczce (QA 2026-12-14). Paczka trafia do publicznych wydań, więc adres jest w praktyce publiczny. Samym adresem da się pisać na ten kanał (także wątki, pliki, dowolna nazwa nadawcy), odczytać, zmienić albo usunąć webhook oraz odczytać, zmienić albo usunąć jego wiadomości przy znanym id. Nie da się czytać innych kanałów ani przenieść webhooka. Zabezpieczenie: kanał widzi tylko autor, rola @everyone na kanale bez wzmianek @everyone/@here i bez TTS (wzmianki webhooka bez bota zależą od uprawnień @everyone), przy nadużyciu nowy webhook i małe wydanie. Odrzucone: adres pobierany z osobnego wydania na GitHub (wymiana bez wydania, ale adres dalej publiczny) i pośrednik Cloudflare (nowa usługa). Agent czytający zgłoszenia traktuje ich treść jako dane, nie polecenia.
- Próba aktualizacji przed v1.3.0 (2026-12-14, paczki `bundle --parts` z commita `4fc2fb8`): nowa wersja zmienia tylko części `python` (`certifi`) i `program`, warstwy audio są te z v1.2.0 (aktualizacja z v1.2.0: 31 MB na Windows, 44 MB na Macu). Instalacje v1.0.0, v1.1.0, v1.1.1 i v1.2.0 postawione ich własnymi instalatorami z wydań (prawdziwe części `python` i `program`, audio jako atrapy z list plików, `stan` z prawdziwego manifestu), z ustawieniami gracza zmienionymi w 4 miejscach oraz zgłoszeniem i dziennikiem gracza:
  - Windows (atrapa gry, v1.2.0 komendą `irm | iex` z lokalnego serwera, reszta z folderu): wszystkie zaliczone. Stan = nowy manifest, komplet plików bez pozostałości (usunięte 365, 19428 i 11839 plików starych wersji), ustawienia gracza bez zmian, `[zgloszenia] zgoda = false` dopisane, loader w grze na folder, companion z paczki czyta ustawienia, adres i `certifi`.
  - Mac (Git Bash z atrapami `codesign`, `pbcopy`, `pgrep`, `xattr`, PlistBuddy i `tar` z dowiązaniami jako skróty, `python3` paczki zastąpiony Pythonem paczki Windows z kodem lektora z folderu Maca): wszystkie zaliczone. Usunięte pliki starych wersji jak na Windows (365, 19428, 11839), `certifi` w `python/lib/python3.12/site-packages`, stary `python/site-packages` zdjęty, ustawienia i pliki gracza jak wyżej. Nadmiarowe były tylko `__pycache__` z kontroli importu (Python tworzy je też na Macu).
  - Instalacja użytkownika (v1.2.0 z ręcznie dograną wersją testową E23) zaktualizowana komendą: ustawienia bez zmian (zgoda `true` została, jedna sekcja `[zgloszenia]`), brak plików spoza manifestu; ponowne uruchomienie mówi „Lektor jest aktualny”.
  - Pułapki próby (nie instalatora): `shasum` z Git Bash dopisuje `\` przed sumą, gdy ścieżka ma ukośniki wsteczne (na Macu ich nie ma), a przekierowanie `*>` w PowerShell 5.1 zamienia pasek postępu `curl` na błąd (próbę uruchamiamy w osobnym procesie).
- Replay sesji 2026-12-14: 45 okien, jeden brak spoza E23: cel `OBJECTIVE_01` po wczytaniu zapisu w Q5 bez odczytu. Przyczyna i poprawka w D122 (tekst z lokalizacji misji, nie z tabel gry).
- Python paczki Windows z `certifi` 2026.10.23: zgłoszenie próbne bez danych z gry założyło wątek na kanale forum (`wyslane.json` z id wątku). Wcześniejsza próba na webhooku kanału tekstowego dała 400 `220003` („Webhooks can only create threads in forum channels”), co potwierdza potrzebę kanału forum.
- Kolejka: wysyłka bez sieci (symulowany `URLError`) zostawia `do_wyslania.json` z jedną próbą; nowy `Sender` po starcie wysyła ją bez komunikatu w grze i usuwa znacznik.
- Paczka Maca: koła `certifi` dla `aarch64-apple-darwin` w `python/site-packages` (`lektor.sh` kopiuje je do `lib/python3.12/site-packages` przy instalacji), `webhook.txt` i `discord.py` w paczce, `bash -n` skryptów bez błędów. Pythona z paczki Maca na Windows uruchomić się nie da: TLS na Macu sprawdza test u znajomego.

### D122 · 2026-12-14 · E24: teksty kluczy z lokalizacji misji

- Przy wczytaniu misji gra dodaje do źródeł I2 jej własną lokalizację (`qloc/<akt>/<misja>`, `LevelLoader`). Ten sam klucz ma w lokalizacjach misji różne teksty: `OBJECTIVE_01` w Q5 to inny cel niż w Q10, Q11 i Q12. Gra szuka klucza w źródłach w kolejności dodania (`LocalizationManager.TryGetTranslation`): tabele gry wygrywają z lokalizacją misji, a między misjami wygrywa misja wczytana w sesji najwcześniej.
- Baza miała jeden tekst na klucz, z pierwszej lokalizacji w bundlach. Skutki w akcie 1 (Q5, Q8–Q12):
  - cel Q5 po wczytaniu zapisu bez odczytu (kwestia z lukami innej misji, gra bez argumentów);
  - w Q5 komunikaty `SETUP_02`–`SETUP_04`, `7A_PLACE`, `TABLE_DONE` i `SYRUS_AMBITION_PAYOFF` czytane tekstem Q11 albo Q12. Replay liczył je jako pełne, bo sprawdza klucz, nie tekst.
- Poprawka:
  - `Game.terms` zapisuje teksty lokalizacji misji (`quest`);
  - `scope.quest_texts` daje kwestii bazowej tekst misji jej pierwszego węzła, a każdy inny tekst to wersja `KLUCZ@misja` (np. `OBJECTIVE_01@q10`) w grupie tej misji, z argumentami jej węzłów. Klucz z tabel gry wersji nie dostaje;
  - companion wybiera wersję o tekście najbliższym tekstowi okna (`Library.quest_variant`, bez tekstu wersja bazowa).
- Audio: `e14_run.sh` (`REL=m4 ELEVEN=0 ASR_FP32=1`), trzy rundy ponownych podejść. Trzy cele Q5 z nazwiskiem Greysdon zostały z uwagą automatu (CER 0,07–0,14 przez zapis „Grace Dona” w Whisperze, końcówka), mowa do końca pliku; odsłuch w teście `docs/E24_Q5_TEST.md`.
- Paczka testowa (commit `fa75972`, nowa warstwa audio 2,8 MB) zainstalowana u użytkownika komendą aktualizacji (pobrane 2 z 7 części, 9 MB, zgoda zachowana). Replay wszystkich 21 dzienników z paczki jej Pythonem i bazą: 638 okien, bez braków, cel Q5 po wczytaniu zapisu czytany. Test w grze: `docs/E24_Q5_TEST.md`.
- Test w grze 2026-12-15 (slot 7, Q5): cel po wczytaniu zapisu przeczytany w całości, kolejne cele w oknach komunikatów, 79 okien i celów bez braków. Użytkownik potwierdził odsłuch i zgodził się na wydanie v1.3.0 (E23 i E24, plugin 1.2.0, paczki z commitu `fa75972`, te same co w teście).
- Zły tekst miały 27 razy klucze misji: Q5 (11), Q12 (9), Q11 (5) i Q9 (2). Q10 i Q8 miały swój tekst.
- m4: 33 nowe kwestie (w tym wersje bohaterów `SETUP_03@q12#…`), 10 poprawionych tekstów w Q5, 47 nowych fragmentów (ok. 3,3 tys. znaków, OmniVoice). Wybór wersji: wszystkie 45 wersje rozpoznane po własnym tekście; w dziennikach z gry cel i komunikaty Q5 z wynikiem 1,0 wobec najwyżej 0,45 dla innych wersji.

## Ustalenia z analiz (fakty, na których opierają się decyzje)

- Unity Audio jest wyłączone w obu buildach (`globalgamemanagers` → `AudioManager.m_DisableAudio = true`). Dźwięk gra obsługuje przez Wwise.
- RTF na GTX 1650 Ti wynosi ok. 2,2 (`analysis/BENCH.md`), więc generowanie na żywo nie zmieści się w 2–3 s.
- Build macOS ma identyczne teksty, audio i klasy hooka jak Windows (`analysis/MAC_REPORT.md`).
- Prolog i Q1 nie potrzebują głosów NPC (mówi tylko Ne’Krul), ale głos systemowy jest potrzebny od razu: 255 kluczy (`analysis/M1_SCOPE.md`). Scena „Welcome Home” dołączona w D15 ma dwie postacie NPC: Adelynn (12 kwestii) i Ronan (4) (`analysis/E2_DATA.md`).
- Argumenty `{n}` mają typy `RawText`, `VariableString`, `EntityName`, `VariableInt`, `ListOfKeys` (`MessageArgument`). Wartości to nazwy wrogów i bohaterów, liczby i teksty innych kluczy.
- Słoty `VARIABLE_HERO1–4` to bohaterowie kolejnych aktywnych graczy (`StoryCharacterModel.GetVariableCharacterIndex`, `ActivePlayers[N]`).
- Próbki stylu (`analysis/tools/style_samples.py`, `analysis/work/qa_samples/`) pokazały, czego wymaga normalizacja:
  - cyfry trzeba zamieniać na słowa z odmianą („na 1 karcie” → „na jednej karcie”);
  - ikony (glify PUA) na słowa;
  - każdy fragment trzeba kontrolować przez ASR, bo przy dzieleniu na zdania jedno zdanie potrafi zniknąć.
- Jest .NET SDK 8 i 10, a uv 0.11.11 jest już zainstalowany.
- E1 (`analysis/E1_HOOK.md`):
  - hook bez Harmony widzi 100% okien `MessageController` i `StoryMessageController`; tekst pluginu zgadza się z ekranem;
  - plugin nie może wołać getterów gry z leniwą inicjalizacją. Wywołanie `I2.Loc.LocalizationManager.CurrentLanguage` przed załadowaniem bundli powodowało crash Wwise przy starcie;
  - cel misji (HUD) i tekst aktywacji wroga (`UIEnemyActivationDialog`) gra pokazuje poza oknami wiadomości;
  - crash przy wyjściu do pulpitu (`mono_jit_cleanup`) występuje tylko z loaderem. Bez moda gra zamyka się czysto (test 2026-11-01).
- E0 (`analysis/BAKEOFF.md`):
  - OmniVoice z góry ustala długość wyniku: domyślnie według tempa referencji (z pauzami, stąd „za wolno”), a `speed` ją skraca;
  - koszt wywołania OmniVoice rośnie z długością całego ciągu (tekst, referencja, wynik), liczonego co krok dwa razy (CFG);
  - modele z transkrypcją referencji potrzebują wycinków ciętych na granicach słów.
- E2 (`analysis/E2_DATA.md`):
  - baza M1: 649 kluczy, 635 do syntezy, 965 unikalnych fragmentów; szacunek E3 ok. 38 h GPU bez retake;
  - wilk wystąpił w losowaniu sesji E1 (`DEFAULT_SPAWN_ENEMY`), więc według D15/D30 jego aktywacje i taktyki są w zakresie;
  - w argumentach `EntityName` gra podaje tylko formę pojedynczą nazwy wroga, u bossa z aliasem w nawiasie;
  - zmienne tekstowe (`VariableString`, część `LocalizationKey`) dostają klucze ustawiane w grafach (`SetStringKey`) albo imiona bohaterów; inwentarz wartości liczymy dla każdej zmiennej osobno;
  - `{n}` w `DEFAULT_SPAWN_ENEMY_MULTI` to lista wszystkich argumentów;
  - wartości luk mają jedno tempo 1,2 (krótki fragment według D34), więc te same nazwy i liczby nie mnożą się przez tempo kwestii;
  - 13 kwestii ma luki znane dopiero w grze (łup `RawText`, listy kluczy, teksty spoza grafów); companion obsłuży je syntezą na żywo albo pominie lukę (E4);
  - zwykły rzeczownik po luce liczbowej zostaje w formie z szablonu; odmieniają się liczebnik i ikony.

## Otwarte kwestie

Kwestie a–u są rozstrzygnięte po porównaniu modeli (D33–D38), x i y w D30 i D31.

| # | Kwestia | Stan |
|---|---|---|
| z | Crash przy wyjściu do pulpitu z loaderem (`mono_jit_cleanup`) | usunięty poprawką MonoMod (D54): test D i wyjście po sesji E5 bez crasha; na Macu sprawdzimy w E6 |
| – | Odczyt aktualizacji celu z licznikiem i nagrania liczników | ustalony w D64, wykonanie w E7 |
| – | Opis misji na mapie: nowe źródło w pluginie | E7 (D55) |
| – | Własny punkt wejścia Doorstop przed startem Unity | działa na Windows (test W1, D58); na Macu sprawdzimy w sesji E6, odłożonej (D61) |
| – | Model dla całej gry | E7 na OmniVoice (D65); cała gra przy większym zakresie (D39) |
| – | `VARIABLE_HERO` bez testu w grze | w sesji E5 |
| – | Wydanie paczek w GitHub Releases | E10 (D76) |
| – | Nowe profile ElevenLabs Laurel i L'trand, chropowatsza Veta; Levirax w akcie 2 | E22 (D120): głosy wybrane 2026-12-05 (Levirax i Delphyndra zamienione), generowanie czeka |
