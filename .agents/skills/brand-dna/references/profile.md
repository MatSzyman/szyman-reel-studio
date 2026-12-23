# Pliki profilu

Pisz konkretnie. Przykład zapisu przy trzech rolkach to „W dwóch z trzech nagrań
po pytaniu od razu pokazujesz wynik (R1 00:01, R3 00:02). W R2 najpierw podajesz
kontekst. W kolejnym odcinku pokaż wynik po pytaniu”. To przykład formy, nie gotowy wniosek.

## DNA.md

# [Marka] — DNA marki osobistej

Data, stan (wstępny lub oparty na powtórzeniach), liczba unikalnych zbadanych filmów
i liczba przesłanych pozycji. Odsyłacz do [analizy](analiza.md).

**Format w jednym zdaniu** — dla kogo, jaki efekt, w jaki rozpoznawalny sposób.

### Przepis na odcinek

| Etap i orientacyjny czas | Co mówisz lub pokazujesz | Kadr, montaż i napisy | Głos, tło i akcenty | Podstawa |
|---|---|---|---|---|
| Otwarcie | | | | |
| Rozwinięcie | | | | |
| Finał | | | | |

### Zasady rozpoznawalności

- Osobno opisz język, obraz, napisy, paletę, typografię, logo i dźwięk. Dla każdej reguły
  podaj krótką instrukcję, licznik x/y i identyfikatory źródeł albo oznaczenie
  „decyzja autora”, „ze strony” lub „propozycja”.
- Oddziel rdzeń od wariantów. Wskaż, czego nie utrwalać jako reguły.
- Wymień dostępne pliki logo i dźwięków oraz brakujące oryginały. Rozpoznanie brzmienia
  nie oznacza dostępności pliku ani zgody na ponowne użycie nagrania.
- Podaj krótki przykład kolejnego odcinka i 3–5 sprawdzalnych pytań przed publikacją.
- Zapisz datowane korekty autora i otwarte kwestie, które realnie zmienią format.

## motion.json

Gdy ustalono ruch, zapisz wersję, źródło, datę decyzji, warstwę, rozmiar kadru i nazwane
warianty w `presets`. Dla każdego podaj punkt odniesienia `origin_pct` w procentach,
pozycję i skalę początkową w `initial` oraz kolejne kroki `steps`. Pola `at` i `duration`
oznaczają sekundy od początku wariantu i czas ruchu. `scale` to skala docelowa (1 = 100%),
`x` i `y` to docelowe przesunięcia w pikselach kadru, `ease` określa przebieg ruchu.
W DNA opisz akcenty słowne, warunki użycia i wyjątki. Oddziel zoom prowadzącego od ruchu
interfejsu. Przy zmianie nagrania dopasuj rytm do nowych słów i pozycję do twarzy.

## analiza.md

# Materiał dowodowy

| ID | Link lub nazwa pliku | Identyfikator treści / SHA-256, jeśli znany | Dostęp i ograniczenia |
|---|---|---|---|

Dla każdej rolki dodaj osobną sekcję z czasem trwania i osią czasu. Zawrzyj przykłady
otwarcia, rozwinięcia, finału oraz dowody dotyczące obrazu, napisów, znaków i dźwięku.
Dla niedostępnych filmów i duplikatów zapisz przyczynę lub ID oryginału.
Dla strony i zasobów podaj źródło, ustalenia i rozbieżności.

### Porównanie

Dostosuj kolumny do liczby filmów. Każda komórka zawiera czas i obserwację, potwierdzony
brak lub „?” z powodem. Gdy y = 0, wpisz „brak danych”.

| Cecha | R1 | R2 | R3 | x/y | Wniosek lub wyjątek |
|---|---|---|---|---|---|

Na końcu zapisz krótkie uzasadnienie wyboru jednego formatu i zmiany względem poprzedniej wersji.
