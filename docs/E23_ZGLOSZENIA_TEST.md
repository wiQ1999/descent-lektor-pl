# E23: test zgłoszeń na Discord (Windows i Mac)

Plugin 1.2.0, paczki testowe przed wydaniem v1.3.0 (D121). Zgłoszenie z gry ma założyć wątek na kanale forum `zgłoszenia` z opisem, zrzutem ekranu (`ekran.jpg`, do 1920 px szerokości) i plikiem `zgloszenie.json`. Bez zgody albo bez sieci zgłoszenie zostaje tylko na komputerze.

Wynik: Windows zaliczony 2026-12-14 (kroki 4–6 i 8, potem zrzut w JPEG). Część Maca pominęliśmy (QA 2026-12-14); zostaje do testu u gracza z Makiem.

## Przed testem (autor)

1. Kanał forum `zgłoszenia` na serwerze ma webhook, a jego adres jest w `.env.discord.local` (wzór: `.env.discord.local.example`).
2. Paczki testowe zbudowane po zapisaniu adresu:
   - Windows: `analysis\work\e23\win\Descent-Lektor-PL`;
   - Mac: `analysis\work\e23\Descent-Lektor-PL-mac-test.zip` (do wysłania znajomemu).

## Windows (lokalnie)

1. Zamknij grę. W obecnym folderze lektora (`%USERPROFILE%\Descent-Lektor-PL`) uruchom `Odinstaluj.cmd`.
2. W paczce testowej uruchom `Zainstaluj.cmd`, potem `Test dźwięku.cmd`.
3. Uruchom grę i wejdź do misji.
4. **Bez zgody.** Ctrl+B w trakcie kwestii:
   - plansza ma 6 kategorii, pole opisu i przyciski „Dalej (Enter)” i „Anuluj (Esc)”;
   - cyfra 2 zaznacza kategorię, kliknięcie pola opisu pozwala pisać, także cyfry, polskie znaki i W, A, S, D, Spację; kamera się nie rusza, a okno gry się nie zamyka;
   - Enter otwiera okno zgody z informacją o pliku `ustawienia.toml` i dwoma przyciskami;
   - „Nie zgadzam się”: komunikat „Zgłoszenie zapisane na tym komputerze”, w folderze zgłoszenia nie ma `do_wyslania.json`, a na Discordzie nie ma nowego wątku.
5. **Zgoda.** Drugie Ctrl+B, kategoria, opis, Enter, „Zgadzam się”:
   - komunikaty „Wysyłanie zgłoszenia…”, potem „Zgłoszenie wysłane autorowi lektora”;
   - w `ustawienia.toml` jest `[zgloszenia] zgoda = true`;
   - na kanale forum jest wątek „[kategoria] klucz · głos · opis” ze zrzutem i `zgloszenie.json`, a w folderze zgłoszenia jest `wyslane.json`.
6. **Bez pytania.** Trzecie zgłoszenie z historii w menu „PL” (przycisk „Zgłoś”): po Enter okno zgody już się nie pokazuje i zgłoszenie wychodzi od razu.
7. **Bez sieci.** Wyłącz Wi-Fi albo odłącz kabel i zrób czwarte zgłoszenie:
   - komunikat „Brak połączenia: zgłoszenie zostanie wysłane później”, w folderze jest `do_wyslania.json`;
   - włącz sieć, zamknij grę i uruchom ją ponownie: po starcie lektora wątek pojawia się na Discordzie bez komunikatu w grze.
8. **Anulowanie.** Ctrl+B, potem Esc: folder zgłoszenia znika.
9. Zamknij grę. Wyślij autorowi folder `logs` z paczki testowej (albo napisz, że wszystko działa).
10. Po teście: `Odinstaluj.cmd` w paczce testowej i powrót do wersji z komendy instalacyjnej (albo aktualizacja po wydaniu v1.3.0).

## Mac (u znajomego)

1. Zamknij grę. Jeśli lektor jest zainstalowany, w folderze `~/Descent-Lektor-PL` kliknij dwukrotnie `Odinstaluj.command`, potem przenieś ten folder np. na Biurko jako kopię.
2. Rozpakuj `Descent-Lektor-PL-mac-test.zip`, przenieś folder `Descent-Lektor-PL` do katalogu domowego i kliknij dwukrotnie `Zainstaluj.command` (szczegóły w `INSTRUKCJA.md` paczki, część „Bez komendy”).
3. Uruchom `Test dźwięku.command`, potem grę.
4. Zrób kroki 4–8 z części Windows. Skróty używają klawisza Control, nie Command.
5. Zamknij grę i odeślij autorowi folder `logs` z `~/Descent-Lektor-PL`.
6. Po teście: odinstaluj paczkę testową i zainstaluj wersję z komendy instalacyjnej.

## Co sprawdza autor

- Wątki z obu systemów: nazwa, embed, zrzut ekranu, `zgloszenie.json` bez tekstów gry, ścieżek, nazwy konta i komputera.
- Dzienniki companiona: zdarzenia `report_channel`, `consent`, `report` i `report_send` (wynik, liczba prób, błąd).
- Mac: brak błędu certyfikatu (`CERTIFICATE_VERIFY_FAILED`) w `report_send`.
