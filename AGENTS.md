# Instrukcje dla Codexa i pozostałych agentów

## Zasady i priorytety

1. Przed każdą pracą przeczytaj [CLAUDE.md](CLAUDE.md). Przed pracą w `reels/` przeczytaj też
   [reels/CLAUDE.md](reels/CLAUDE.md). Oba pliki obowiązują wszystkich agentów.
2. Przestrzegaj instrukcji systemowych i deweloperskich, następnie wyraźnych poleceń użytkownika.
   W ramach projektu stosuj zasady studia, a w `reels/` ich szczegółowe rozwinięcie. Ten plik określa dobór skilli.
3. Zasady studia mają pierwszeństwo przed domyślnymi ustawieniami skilli. Dla tego samego etapu
   preferuj właściwy skill studia (`szyman-*` lub `brand-dna`), następnie skill specjalistyczny, na końcu ogólny.
   Przy rolce o zmianach produktu zachowaj 9:16, nawet jeśli szablon przewiduje kwadrat.
4. Jeśli dwie instrukcje tego samego poziomu wykluczają się, wybierz bardziej szczegółową dla danego zadania.
   Gdy nadal brakuje decyzji wpływającej na wynik, zapytaj o nią i kontynuuj niezależne prace.

## Dobór skilli na żądanie

1. Ustal oczekiwany wynik, dostępne materiały i bieżący etap. Rozpoznawaj intencję po polsku i angielsku,
   także bez nazw skilli. Wzmianka w cytacie, ścieżce lub dokumentacji sama nie uruchamia skilla.
   Przy poprawce README, operacji Git czy pytaniu o zasady pomiń produkcję filmu.
2. Jeśli użytkownik wskazał skill do użycia, uwzględnij go wraz z wymaganymi zależnościami.
   W pozostałych przypadkach wybierz z mapy najwęższy zestaw wystarczający do wykonania zadania.
   Przy tworzeniu, zmianie lub renderowaniu filmu zawsze zacznij od `hyperframes`.
3. „Załaduj `x`”, `$x` w Codexie i `/x` w instrukcjach studia oznaczają przeczytanie
   `.agents/skills/x/SKILL.md` przed danym etapem.
   Czytaj tylko potrzebne instrukcje i wskazane w nich materiały dla bieżącego kroku.
   Nie wczytuj całego katalogu. Nie czytaj ponownie niezmienionego skilla, jeśli masz go już w kontekście.
4. Łącz skille przez wyniki etapów. Przekazuj dalej zatwierdzony tekst, pliki, czasy słów, pomiary i decyzje.
   Nie powtarzaj pomiarów, transkrypcji ani montażu, jeśli dane są aktualne. Po zmianie wejścia przelicz tylko
   zależne wyniki. Każdy etap wykonaj raz, nawet jeśli kilka skilli go zaleca.
5. Zatrzymaj się na zamówionym wyniku lub wymaganej akceptacji. Prośba o scenariusz, analizę stylu,
   ścieżkę audio lub miniaturę nie oznacza zlecenia całego filmu.

## Kolejność pracy

Czytaj sekwencje od lewej do prawej. Pomiń kroki, których wynik już masz. Przy kilku celach połącz
sekwencje w kolejności zależności. Najpierw ustal treść i montaż głosu, potem czasy słów, animację i napisy.
Cały film ma jedną wspólną planszę i jeden eksport.

| Polecenie lub cel | Kolejność i granice zadania |
|---|---|
| „Ustal DNA marki z moich rolek” | `brand-dna` → analiza każdej rolki i opcjonalnie strony → jeden format z dowodami → zapis lokalnego profilu. Przy kolejnych linkach w tej samej analizie kontynuuj bez ponownego wywołania. |
| „Zrób rolkę według mojego DNA” | `hyperframes` → `brand-dna` do odczytu profilu → odpowiednia ścieżka produkcji. |
| „Napisz lub popraw scenariusz rolki” | Pracuj bez skilli do pisania i przeredagowywania tekstu. Przy poprawkach zachowaj styl autora i zmieniaj tylko to, o co prosi. |
| „Zrób rolkę edukacyjną od zera” | `hyperframes` → ustalenie tekstu, jeśli go brakuje → nagranie i czasy słów → rekomendacje, test monotonii i akceptacja planu → animacja → plansza. |
| „Zmontuj moje zdjęcia jak w tej rolce” | `hyperframes` → `szyman-style-copy` → `hyperframes-cli` do pomiarów → własne materiały i ustalenie dźwięku → animacja → porównanie cięć przez `diff` → plansza. Oryginał służy wyłącznie do analizy. |
| „Zrób z mojego MP4 edytowalny projekt” | `hyperframes` → `reverse-any-video` → rekonstrukcja. Jeśli punktem wyjścia jest kod projektu, wybierz zamiast tego `remotion-to-hyperframes`. |
| „Dodaj napisy jak na TikToku” | `hyperframes` → `szyman-karaoke-captions` → czasy słów → projekt z `tools/captions/` → plansza. Przy zwykłej warstwie napisów w komponowanej scenie wybierz `captions-overlay`. |
| „Wycisz prowadzącego” | `szyman-speaker-split` → oznaczenie wypowiedzi → wyciszenie. Przy zmianie samego dźwięku zachowaj istniejący obraz bez ponownego renderowania. |
| „Podmień głos i dodaj napisy” | `hyperframes` → `szyman-speaker-split`, jeśli brakuje podziału → `szyman-revoice-merge` z nowym nagraniem → `szyman-karaoke-captions` z czasami słów po podmianie → plansza. |
| „Ożyw ekran z Figmy” | `hyperframes` → `figma` → `motion-doctrine` do planu ruchu → `oversized-cursor`, jeśli akcję prowadzi wskaźnik → animacja → plansza. |
| „Napraw błysk między scenami” | `hyperframes` → `seam-craft` → przy zmianie animacji zastosuj reguły GSAP. |
| „Sprawdź, czemu render jest pusty” | `hyperframes` → `hyperframes-cli` → sprawdź ścieżki zasobów, kod i klatkę z istniejącego pliku. Sama diagnoza nie wymaga pełnego renderu. |

### Wspólne etapy filmu

- **HyperFrames Studio.** Na początku tworzenia lub poprawiania rolki w HyperFrames powiedz użytkownikowi,
  że w przeglądarce może oglądać postępy, przewijać oś czasu i zaznaczać elementy w zakładce Design.
  Gdy tylko projekt można otworzyć, użyj działającego podglądu tej rolki lub uruchom go poleceniem
  `npx hyperframes preview hf` z katalogu `reels/<slug>/`. Sprawdź adres i od razu podaj klikalny link
  do projektu z aktualnym portem, jeszcze przed pokazaniem planszy.
- **Plan ruchu.** Przy przejściach między scenami zacznij od `motion-doctrine`. Dobierz `cut-the-curve`
  do przebiegu ruchu, a `seam-craft` do łączenia warstw. Przed użyciem CLI załaduj `hyperframes-cli`.
- **Animacja.** Przed pierwszą linią kodu animacji załaduj kolejno `gsap-core` → `gsap-timeline`,
  również przy poprawkach. Przed użyciem wtyczek lub funkcji pomocniczych dołącz odpowiednio
  `gsap-plugins` lub `gsap-utils`. Używaj jednej wstrzymanej osi czasu na kompozycję.
  Pomijaj wzorce przewijania, React, `matchMedia` i losowość bez ziarna.
- **Plansza.** Projekt trzymaj w `reels/<slug>/hf/`. Z klatek `npx hyperframes snapshot` złóż przez
  `tools/sheet.py` jedną planszę zgodnie z zasadami studia. Zachowaj marginesy 130 px w pełnym kadrze
  i sprawdź podgląd przycięty o 90 px z każdej strony. Pokaż planszę i poczekaj na akceptację.
- **Eksport.** Po akceptacji wykonaj jeden pełny render przez `npx hyperframes render` do
  `reels/<slug>/out/`. Sprawdź klatkę z pliku i głośność, podaj ścieżkę i czas trwania.
  Pomiń dodatkowe pętle ocen. Weryfikację przez `verify.py` lub Whisper uruchamiaj tylko na prośbę.
  Odróżniaj ją od transkrypcji wejścia potrzebnej do napisów lub podziału rozmowy.

## Mapa 41 skilli

### Studio (5)

| Skill | Kiedy go wybrać |
|---|---|
| `brand-dna` | Wspólny format wielu rolek, DNA marki osobistej, porównanie ze stroną, zapis, aktualizacja lub użycie profilu. |
| `szyman-style-copy` | Przeniesienie stylu konkretnej rolki z linku lub pliku na własne treści. |
| `szyman-karaoke-captions` | Napisy wtopione w film, podświetlanie słów, odtworzenie samych napisów z przykładu. |
| `szyman-speaker-split` | Oznaczenie rozmówców, izolacja głosu lub wyciszenie jednej osoby. |
| `szyman-revoice-merge` | Wstawienie nowego nagrania w odpowiednie miejsca dialogu z zachowaniem czasu. |

### HyperFrames (16)

| Skill | Kiedy go wybrać |
|---|---|
| `hyperframes` | Pierwszy krok pracy nad obrazem filmu, także przy przeróbkach i eksporcie. |
| `hyperframes-cli` | Przed obsługą CLI, np. inicjalizacją, pomiarami, podglądem, porównaniem, renderem lub diagnostyką. |
| `hyperframes-registry` | Przed ręcznym tworzeniem konkretnego efektu, wykresu, przejścia lub gotowego komponentu sprawdź katalog. |
| `media-use` | Pozyskiwanie, przygotowanie i korekcja materiałów, lektor, miks. Zachowaj zasady studia dotyczące muzyki i efektów. |
| `figma` | Przeniesienie projektu, zasobów lub stanów interfejsu z Figmy do filmu. |
| `slideshow` | Prezentacja na żywo ze slajdami, nawigacją i notatkami prelegenta. Pokaz zdjęć w MP4 to film. |
| `remotion-to-hyperframes` | Migracja istniejącej animacji, np. z Remotion, Lottie, HTML lub innego narzędzia. |
| `reverse-any-video` | Odtworzenie konkretnego materiału wideo jako edytowalnych scen. |
| `style-sampling` | Nowy odcinek w wybranym stylu z katalogu, bez kopiowania jednej wskazanej rolki. |
| `motion-doctrine` | Przed zaplanowaniem ciągłości ruchu, kierunku i powiązań między scenami. |
| `cut-the-curve` | Cięcie w ruchu, dopasowanie prędkości, kaskadowe wejścia lub przesunięcia grup. |
| `seam-craft` | Techniczne połączenie scen, nakładanie warstw, usuwanie błysków na cięciach. |
| `oversized-cursor` | Prowadzenie wzroku kursorem, kliknięcia inicjujące akcje i przejścia w interfejsie. |
| `captions-overlay` | Rozmieszczenie i hierarchia napisów nad sceną, np. w filmie produktowym. |
| `changelog-video` | Film o zmianach produktu na podstawie listy aktualizacji. |
| `agent-wrapped` | Filmowe podsumowanie pracy z agentem na podstawie wskazanej historii lub notatek. |

### GSAP (8)

| Skill | Kiedy go wybrać |
|---|---|
| `gsap-core` | Podstawy animacji, przebieg zmian, czas trwania, opóźnienia i sekwencje wejść. |
| `gsap-timeline` | Oś czasu, etykiety, synchronizacja i nakładanie animacji. |
| `gsap-plugins` | Wtyczki, np. SplitText, MotionPath, CustomEase, Flip. |
| `gsap-utils` | Przeliczanie zakresów i interpolacja, np. `mapRange`, `interpolate`, `wrap`, `clamp`. |
| `gsap-performance` | Diagnoza zacięć i kosztownych operacji na układzie strony lub sceny. |
| `gsap-scrolltrigger` | Tylko poza filmem, gdy animacją strony steruje przewijanie. |
| `gsap-react` | Tylko poza filmem, przy integracji GSAP z React lub Next.js. |
| `gsap-frameworks` | Tylko poza filmem, przy integracji z Vue, Svelte i innymi frameworkami poza Reactem. |

### Higgsfield (9)

Wybieraj według potrzebnego materiału. Przy rolkach te skille mogą dostarczyć zasoby lub pomóc w planowaniu.
Kompozycję i końcowy render filmu wykonuj w HyperFrames.

| Skill | Kiedy go wybrać |
|---|---|
| `higgsfield-generate` | Generowanie lub edycja pojedynczego zasobu, np. obrazu, klipu lub modelu 3D, gdy brak bardziej szczegółowego skilla. |
| `higgsfield-soul-id` | Utworzenie spersonalizowanej postaci. Przekaż jej identyfikator do `higgsfield-generate`, jeśli potrzebne są ujęcia. |
| `higgsfield-brandkit` | Identyfikacja wizualna, logo, kolory, typografia i księga marki. |
| `higgsfield-product-photoshoot` | Sesja produktowa, zdjęcia studyjne lub produkt w użyciu. |
| `higgsfield-marketplace-cards` | Karty produktu, infografiki i zestawy zdjęć do oferty sprzedażowej. |
| `higgsfield-youtube-thumbnail` | Miniatura YouTube lub okładka rolki po ustaleniu tematu i wyglądu filmu. |
| `higgsfield-faceless-video` | Plan i materiały do filmu z narracją bez prowadzącego w kadrze, np. ilustrowanej historii. |
| `higgsfield-video-explainer` | Wyłącznie jawne wywołanie lub kontynuacja starszego projektu Higgsfield. |
| `higgsfield-websites` | Osobne zadanie stworzenia strony, aplikacji lub gry w Higgsfield. |

### Narzędzia agenta (3)

| Skill | Kiedy go wybrać |
|---|---|
| `find-skills` | Wyszukanie lub instalacja dodatkowej umiejętności na prośbę użytkownika. |
| `skill-creator` | Utworzenie, zmiana lub testowanie samego skilla i jego wyzwalaczy. |
| `caveman` | Na życzenie bardzo zwięzłych odpowiedzi. Zachowaj wymagane informacje w raporcie. |

## Dostępność i aktualizacja

- Źródła pięciu skilli studia są w `.agents/skills/szyman-*/` i `.agents/skills/brand-dna/`. Czytaj i edytuj je bezpośrednio.
  Codex korzysta z nich po sklonowaniu repozytorium. Nie kopiuj skilli z `.claude/` do `.agents/`.
- Dla skilli zewnętrznych sprawdź `.agents/skills/<nazwa>/SKILL.md`, następnie dostępne instalacje
  Codexa i `.claude/skills/<nazwa>/SKILL.md` w projekcie. Sam wpis w `skills-lock.json` nie potwierdza instalacji.
- Jeśli opcjonalnego skilla brakuje, użyj odpowiedniej dostępnej instrukcji lub narzędzia studia.
  Jeśli brakuje wymaganego skilla, wskaż jego nazwę i sposób instalacji, wykonaj niezależne kroki
  i wstrzymaj tylko zależny etap. Nie deklaruj użycia nieprzeczytanych instrukcji.
- `npm run setup:codex` służy wyłącznie do instalacji zewnętrznych skilli dla Codexa.
  `npm run setup` przygotowuje środowisko Claude Code, w tym lokalne kopie skilli studia.
- Po zmianie zestawu porównaj mapę z kluczami `skills` w `skills-lock.json` i katalogami
  `.agents/skills/szyman-*/` oraz `.agents/skills/brand-dna/`. Zaktualizuj nazwy, warunki wyboru i zależności.
