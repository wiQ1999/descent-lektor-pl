# Test E24: cel i komunikaty Q5 (D122)

Wersja: v1.3.0 przed wydaniem (E23 i E24), plugin 1.2.0. Paczkę instaluje lokalnie Claude, jak w teście E23.

**Wynik:** zaliczony 2026-12-15 (slot 7).

## Co się zmieniło

- Po wczytaniu zapisu w Q5 lektor czyta cel misji. Wcześniej go pomijał.
- Komunikaty na początku Q5 (ustawienie planszy i bohaterów) i kilka komunikatów w trakcie Q5 lektor czyta tekstem Q5. Wcześniej czytał tekst z Q11 albo Q12.
- Te same klucze w Q10, Q11 i Q12 mają teraz własne nagrania. Q8 i Q9 dzielą dwa komunikaty planszy, a w Q9 też są teraz własne.

## Lista kontrolna

1. Uruchom grę i wczytaj zapis w trakcie Q5.
   - [ ] Po wczytaniu lektor czyta cel misji widoczny na górze ekranu, a tekst zgadza się z ekranem.
   - [ ] Nazwisko profesora na końcu celu brzmi w całości (automat miał uwagę do końcówki, Whisper słyszy je jako dwa słowa).
2. Jeśli masz zapis przed Q5 albo gra pozwala zacząć Q5 od nowa, zacznij misję.
   - [ ] Komunikaty ustawienia planszy na początku misji czyta lektor, a tekst zgadza się z oknem.
   - [ ] Pierwszy cel misji jest czytany i zgadza się z ekranem.
3. Zagraj kilka tur w Q5.
   - [ ] Komunikaty i cele zgadzają się z tekstem na ekranie.
4. Jeśli coś się nie zgadza, zgłoś to w grze (Ctrl+B, kategoria 6 „inne” z krótkim opisem albo 3 „cisza”, gdy lektor milczy) albo zapisz godzinę.
5. Zamknij grę i daj znać. Claude sprawdzi dzienniki (`logs/` paczki) i zrobi replay sesji.

Q10–Q12 sprawdzimy przy okazji kolejnych sesji. Wybór wersji sprawdza automat na tekstach bazy (D122).
