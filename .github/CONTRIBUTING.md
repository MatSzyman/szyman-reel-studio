# Jak zgłosić zmianę

1. Utwórz [fork repozytorium](https://github.com/MatSzyman/szyman-reel-studio/fork) i załóż w nim gałąź z aktualnego `main`.
2. Przeczytaj [zasady studia](../CLAUDE.md). Przy zmianach w `reels/` sprawdź też [zasady tworzenia rolek](../reels/CLAUDE.md).
3. Skup się na jednym problemie. Przy poprawce błędu dodaj test, który odtwarza problem, lub podaj kroki do ręcznego sprawdzenia.
4. Wyślij gałąź do swojego forka. [Otwórz pull request](https://github.com/MatSzyman/szyman-reel-studio/compare) do `MatSzyman/szyman-reel-studio` na gałąź `main`. Możesz pisać po polsku lub angielsku.

## Sprawdzenie zmian

Podstawowe testy uruchom z katalogu głównego projektu w Pythonie 3.12. Nie wymagają pobierania modeli ani nagrań.

```sh
python -m unittest discover -s tests -v
```

W opisie PR podaj wynik testów i wymień rzeczy, których nie udało się sprawdzić. Jeśli zmiana dotyczy obrazu lub dźwięku, opisz sposób odtworzenia efektu. Pomiń prywatne nagrania, klucze API, pliki sesji i materiały, których nie możesz udostępniać.

## Przegląd i scalenie

GitHub Actions sprawdza składnię i uruchamia testy. Przy pierwszym zgłoszeniu z forka uruchomienie może wymagać zgody opiekuna. Gdy PR jest gotowy do przeglądu, GitHub prosi o ocenę @MatSzyman. Poprawki wysyłaj na tę samą gałąź w forku. Zmiany do `main` scala właściciel repozytorium.
