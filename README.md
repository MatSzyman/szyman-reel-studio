<p align="center">
  <img src="brand/logo/logo.svg" width="140" alt="Logo Szyman Reels Studio">
</p>

<h1 align="center">Szyman Reels Studio</h1>

<p align="center">
  <b>Twórz pionowe rolki 9:16 w Claude Code lub Codexie.</b><br>
  Sceny powstają w HTML i Three.js, animacje w GSAP, a HyperFrames renderuje film klatka po klatce.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencja-MIT-E1306C?style=flat-square" alt="Licencja MIT"></a>
  <a href="https://hyperframes.heygen.com"><img src="https://img.shields.io/badge/HyperFrames-0.10.46-F56040?style=flat-square" alt="HyperFrames 0.10.46"></a>
  <img src="https://img.shields.io/badge/node-22.20.0%2B-FCAF45?style=flat-square" alt="Node.js 22.20.0 lub nowszy">
  <img src="https://img.shields.io/badge/python-3.12-C13584?style=flat-square" alt="Python 3.12">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Claude_Code-gotowe-5851DB?style=flat-square" alt="Gotowe do pracy z Claude Code"></a>
</p>

<p align="center">
  <a href="#szybki-start">Szybki start</a> ·
  <a href="#dna-marki-osobistej">DNA marki osobistej</a> ·
  <a href="#umiejętności-agenta">Umiejętności agenta</a> ·
  <a href="#narzędzia">Narzędzia</a> ·
  <a href="#instalacja-ręczna">Instalacja ręczna</a> ·
  <a href="#licencja">Licencja</a>
</p>

---

Opisz pomysł na rolkę lub podaj link do filmu, którego styl chcesz wykorzystać. Agent pomoże Ci napisać scenariusz,
dopasować animacje do nagrania i przygotować dźwięk oraz napisy. **Przed wyrenderowaniem filmu zobaczysz planszę
z kluczowymi kadrami** i zdecydujesz, czy coś zmienić.

Każda klatka zależy wyłącznie od czasu na osi animacji. Dzięki temu możesz podejrzeć dowolny moment filmu
bez odtwarzania go od początku.

| Element | Zasady studia |
|---|---|
| Obraz | 1080 × 1920 px, H.264 przy 30 kl./s (CRF 16) lub 10-bitowy HEVC przy 60 kl./s |
| Kompozycja | Co najmniej 130 px odstępu od lewej i prawej krawędzi dla napisów i grafiki |
| Animacja | Jedna wstrzymana oś czasu GSAP na kompozycję, stałe ziarno losowości, sceny 3D w Three.js |
| Dźwięk | Muzyka i efekty generowane w kodzie, akcenty dopasowane do rytmu, głośność −14 LUFS w gotowym pliku stereo |

## Szybki start

Otwórz [Claude Code](https://claude.com/claude-code) lub [Codex](https://github.com/openai/codex) w katalogu,
w którym chcesz umieścić repozytorium. Wklej poniższe polecenie. Jeśli masz już lokalną kopię projektu,
przejdź do [instalacji ręcznej](#instalacja-ręczna) i pomiń klonowanie.

```text
Przygotuj Szyman Reels Studio do pierwszego uruchomienia.

1. Sprawdź, czy w PATH są Git, Node.js 22.20.0 lub nowszy, Python 3.12 oraz ffmpeg i ffprobe.
   Jeśli czegoś brakuje, podaj polecenie instalacji dla mojego systemu i poczekaj.
2. Wykonaj git clone https://github.com/MatSzyman/szyman-reel-studio.git i przejdź do szyman-reel-studio/.
   Przeczytaj AGENTS.md, CLAUDE.md, reels/CLAUDE.md oraz README.md.
3. Zainstaluj umiejętności agenta. W Claude Code użyj npm run setup, a w Codexie npm run setup:codex.
4. Utwórz środowisko .venv w katalogu projektu i zainstaluj w nim pakiety z requirements.txt.
   Zanim zainstalujesz requirements-voice.txt, zapytaj mnie o zgodę. Pakiety do obróbki głosu
   (m.in. torch i faster-whisper) zajmują kilka GB, ale zarekomenduj jako warte instalacji.
5. Uruchom kolejno npx --yes hyperframes@0.10.46 browser ensure i npx --yes hyperframes@0.10.46 doctor.
6. Podsumuj, co udało się zainstalować, co się nie powiodło i które opcjonalne testy pominięto.
   Nie rozpoczynaj pracy nad filmem ani nie twórz commitów.
```

## DNA marki osobistej

Wybierz trzy rolki, po których widzowie rozpoznają Twój styl. Najlepiej, jeśli każda dotyczy
innego tematu z tej samej serii. Po [przygotowaniu studia](#szybki-start) wklej do rozmowy
poniższe polecenie i zastąp pola w nawiasach własnymi linkami. Ostatni wiersz jest opcjonalny.

```text
brand dna

Ustal DNA mojej marki osobistej. Przeanalizuj każdą rolkę, wybierz jeden
wspólny format i zapisz go w brand-dna. Pokaż, po czym go poznajesz.
[link do rolki 1]
[link do rolki 2]
[link do rolki 3]
Moja strona [adres strony]
```

W Codexie możesz też zacząć od `$brand-dna`, a w Claude Code od `/brand-dna`.
Możesz dołączyć oryginał logo lub krótki sygnał dźwiękowy. Jeśli platforma blokuje odczyt,
prześlij brakujący film jako MP4. Nie wklejaj danych logowania.

Agent sprawdzi otwarcia, sposób mówienia, montaż, napisy, logo i dźwięk. Porówna je ze stroną,
jeśli ją podasz. Przy każdej regule zobaczysz, w ilu rolkach wystąpiła i w których sekundach.
W `.agents/skills/brand-dna/profiles/<marka>/` powstaną dwa lokalne pliki.

- **DNA.md** zawiera przepis na kolejny odcinek, warianty i listę kontrolną.
- **analiza.md** zawiera obserwacje dla każdej rolki, porównanie i brakujące dane.

W nowej rozmowie w tym samym projekcie napisz np. „Według mojego DNA zaproponuj otwarcie
rolki o nagrywaniu ekranu”. Żeby poprawić profil, wystarczy „Zaktualizuj moje DNA. Od teraz
rezygnuję z muzyki pod głosem”. Profile i materiały robocze w `temp/brand-dna/` są wyłączone z Git.

## Umiejętności agenta

Umiejętności to zestawy instrukcji, które agent dobiera do zadania. Swoje zadanie możesz opisać po polsku.
Własne umiejętności studia znajdziesz w [`.agents/skills/`](.agents/skills/).

| Umiejętność | Co robi |
|---|---|
| [`brand-dna`](.agents/skills/brand-dna/SKILL.md) | Porównuje rolki i opcjonalną stronę, zapisuje rozpoznawalne cechy marki oraz jeden format do kolejnych odcinków. |
| [`szyman-style-copy`](.agents/skills/szyman-style-copy/SKILL.md) | Analizuje montaż przykładowej rolki z Instagrama lub z pliku za pomocą `npx hyperframes measure`. Tworzy film w tym stylu z Twoich zdjęć, ujęć i tekstów. |
| [`szyman-karaoke-captions`](.agents/skills/szyman-karaoke-captions/SKILL.md) | Wtapia w obraz napisy, które podświetlają kolejne słowa w rytm wypowiedzi. |
| [`szyman-speaker-split`](.agents/skills/szyman-speaker-split/SKILL.md) | Rozpoznaje, kiedy mówi każda z osób. Pozwala wyciszyć wybranego rozmówcę lub zostawić tylko jego głos. |
| [`szyman-revoice-merge`](.agents/skills/szyman-revoice-merge/SKILL.md) | Wstawia do oryginalnego dialogu nową wersję wypowiedzi, np. nagranie przetworzone w ElevenLabs. |

<details>
<summary><b>Umiejętności zewnętrzne i ich źródła</b></summary>

Skrypt [`tools/install-skills.mjs`](tools/install-skills.mjs) używa `skills@1.11.0` i odtwarza wersje
zapisane w [`skills-lock.json`](skills-lock.json). Sprawdza sumy kontrolne i pozostawia plik bez zmian.
Każdy zestaw zachowuje licencję swojego repozytorium.

- `npm run setup` instaluje zewnętrzne umiejętności dla Claude Code i kopiuje `szyman-*` oraz `brand-dna` bez profili
  z `.agents/skills/` do `.claude/skills/`.
- `npm run setup:codex` instaluje zewnętrzne umiejętności dla Codexa. Codex czyta umiejętności studia bezpośrednio z `.agents/skills/`.

| Źródło | Umiejętności |
|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `slideshow`, `figma`, `remotion-to-hyperframes`, `reverse-any-video`, `style-sampling`, `motion-doctrine`, `seam-craft`, `cut-the-curve`, `captions-overlay`, `oversized-cursor`, `changelog-video`, `agent-wrapped` |
| [greensock/gsap-skills](https://github.com/greensock/gsap-skills) | `gsap-core`, `gsap-timeline`, `gsap-plugins`, `gsap-utils`, `gsap-performance`, `gsap-scrolltrigger`, `gsap-react`, `gsap-frameworks` |
| [higgsfield-ai/skills](https://github.com/higgsfield-ai/skills) | `higgsfield-generate`, `higgsfield-soul-id`, `higgsfield-video-explainer`, `higgsfield-brandkit`, `higgsfield-product-photoshoot`, `higgsfield-marketplace-cards`, `higgsfield-youtube-thumbnail`, `higgsfield-websites`, `higgsfield-faceless-video` |
| Pozostałe źródła | [`skill-creator`](https://github.com/anthropics/skills), [`find-skills`](https://github.com/vercel-labs/skills), [`caveman`](https://github.com/juliusbrussee/caveman) |

</details>

## Narzędzia

| Ścieżka | Zastosowanie |
|---|---|
| [`tools/audio/`](tools/audio/) | Transkrypcja w Whisperze, ustalanie czasu wypowiadania słów za pomocą MMS, oznaczanie rozmówców, wyciszanie i podmiana głosu |
| [`tools/captions/`](tools/captions/) | Generowanie projektu HyperFrames i wtapianie napisów z podświetlaniem słów |
| [`tools/motion/`](tools/motion/README.md) | Montaż głosu, synteza efektów dźwiękowych i miksowanie ścieżek |
| [`tools/download/`](tools/download/) | Pobieranie materiałów z Instagrama i LinkedIna do katalogu `temp/` za pomocą yt-dlp |
| [`tools/sheet.py`](tools/sheet.py) | Łączenie klatek z `npx hyperframes snapshot` w jedną planszę do oceny filmu |
| [`tools/synth.py`](tools/synth.py) | Syntezator do tworzenia muzyki oparty na NumPy |
| [`tools/lib/`](tools/lib/) | Lokalna kopia GSAP i pamięć tymczasowa dla izolowanego podglądu Studio |
| [`tools/check-preview.cjs`](tools/check-preview.cjs) | Test konsoli, izolacji pamięci i ponownego otwarcia podglądu |

### Synchronizacja słów z nagraniem

W pliku `lines.json` dla [`align_words.py`](tools/audio/align_words.py) wpisz wymowę liczb i skrótów
w mapie `spoken`. Jedna liczba może odpowiadać kilku wypowiedzianym słowom.

```json
{
  "lines": [{"text": "Mam 240 klatek."}],
  "spoken": {"240": "dwieście czterdzieści"}
}
```

Wynik zachowa zapis `240` i jeden przedział czasu. Skrypt zachowuje też pisownię słów takich jak
`Łódź`, `café` czy `Müller`. Przed wczytaniem nagrania zgłasza wszystkie elementy bez wymowy.
Usuń z tekstu niewypowiadane, osobno stojące znaki, np. pauzy i emoji.

### Podgląd HyperFrames Studio

W projektach tworzonych przez generator napisów poprawka jest dołączana automatycznie.
W pozostałych projektach skopiuj [`preview-storage.js`](tools/lib/preview-storage.js) do `hf/assets/lib/`
i wstaw `<script src="assets/lib/preview-storage.js"></script>` przed GSAP w `hf/index.html`.
Gdy przeglądarka blokuje dostęp do `localStorage` w izolowanej ramce, dane podglądu znikają po jej
przeładowaniu. Pamięć samego edytora pozostaje bez zmian.

Opcjonalny test wymaga Chrome i `puppeteer-core`. Przekaż adres uruchomionego projektu z aktualnym portem.

```sh
npm install --no-save --package-lock=false puppeteer-core
node tools/check-preview.cjs "http://localhost:3002/#project/hf"
```

Jeśli Chrome jest w niestandardowej lokalizacji, ustaw zmienną `CHROME` na ścieżkę do pliku wykonywalnego.

### Pobieranie materiałów

W aktywnym środowisku Pythona uruchom wybrane polecenie z katalogu głównego projektu.
Skrypt poprosi o adres wpisu lub rolki. Możesz też podać adres w cudzysłowie po nazwie skryptu.

```sh
python tools/download/download_video.py               # Instagram, film MP4
python tools/download/download_audio.py --format m4a  # Instagram, dźwięk w M4A, MP3 (domyślnie) lub WAV
python tools/download/download_linkedin.py            # LinkedIn, tekst wpisu oraz film lub zdjęcia
```

> [!NOTE]
> Instagram może wymagać zalogowania. W takim przypadku wyeksportuj z przeglądarki plik `cookies.txt`
> dla aktywnej sesji i zapisz go w `tools/download/` lub podaj ścieżkę przez `--cookies`.
> Plik zawiera dane sesji. Zachowaj go dla siebie. Git ignoruje go w domyślnej lokalizacji.

### Zasady i dokumentacja

| Plik | Zawartość |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | Zasady renderowania, oprawy graficznej, dźwięku i akceptacji planszy |
| [`AGENTS.md`](AGENTS.md) | Instrukcje dla Codexa i pozostałych agentów oraz lokalizacja ich umiejętności |
| [`reels/CLAUDE.md`](reels/CLAUDE.md) | Marginesy boczne, sceny 3D, typowe problemy z renderowaniem, eksport HEVC przy 60 kl./s i zasady tworzenia rolek |
| [`reels/PROMPT_style_copy.md`](reels/PROMPT_style_copy.md) | Gotowe polecenia do odtwarzania stylu przykładowej rolki krok po kroku |

## Instalacja ręczna

Potrzebujesz Gita, Node.js w wersji 22.20.0 lub nowszej z npm i npx, Pythona 3.12 oraz programów
`ffmpeg` i `ffprobe` dostępnych w zmiennej `PATH`.

### 1. Pobierz projekt i zainstaluj umiejętności

Jeśli repozytorium jest już na dysku, otwórz terminal w jego katalogu głównym i pomiń poniższe dwa polecenia.

```sh
git clone https://github.com/MatSzyman/szyman-reel-studio.git
cd szyman-reel-studio
```

Wybierz polecenie dla swojego agenta.

| Agent | Polecenie |
|---|---|
| Claude Code | `npm run setup` |
| Codex | `npm run setup:codex` |

Po instalacji agent ma dostęp do **41 umiejętności**. W repozytorium jest 5 umiejętności studia,
a instalator odtwarza 36 zewnętrznych, w tym 6 z katalogu `.agents/skills/` projektu HyperFrames.
Jeśli po starszej instalacji brakuje tych sześciu umiejętności, uruchom ponownie polecenie z tabeli.

### 2. Przygotuj środowisko Pythona

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS i Linux (Bash lub Zsh)**

```sh
python3.12 -m venv .venv
source .venv/bin/activate
```

Po aktywacji środowiska zainstaluj podstawowe pakiety. To polecenie jest takie samo na wszystkich systemach.

```sh
python -m pip install -r requirements.txt
```

Jeśli chcesz korzystać z transkrypcji, synchronizacji słów lub rozpoznawania rozmówców, doinstaluj
pakiety do obróbki głosu. Razem z PyTorch zajmują kilka GB.

```sh
python -m pip install -r requirements-voice.txt
```

### 3. Przygotuj HyperFrames

Pierwsze polecenie przygotowuje przeglądarkę Chrome, a drugie sprawdza konfigurację środowiska.

```sh
npx --yes hyperframes@0.10.46 browser ensure
npx --yes hyperframes@0.10.46 doctor
```

Uruchom ponownie agenta w katalogu głównym projektu.

## Co zostaje na Twoim dysku

Każdy projekt trafia do osobnego katalogu `reels/<slug>/`. Poniższe pliki i katalogi są wykluczone z kontroli wersji
przez reguły w [`.gitignore`](.gitignore).

- nagrania i wygenerowany dźwięk (`*.wav`, `*.mp3`, `*.m4a`),
- gotowe filmy w `out/` (planszę `out/sheet.png` możesz dodać do repozytorium),
- materiały innych twórców w `src/` i kadry z analizy w `analiza/`,
- Twoje zdjęcia w `my_photos/` i ich kopie w `hf/assets/photos/`,
- lokalne kopie bibliotek w `hf/assets/lib/` (plik GSAP znajdziesz w `tools/lib/`).

## Licencja

Kod i dokumentacja są dostępne na [licencji MIT](LICENSE). Fonty i biblioteki mają własne licencje
wymienione w pliku [`LICENSE`](LICENSE).

---

<p align="center">
  <sub>Projekt powstał z użyciem <a href="https://claude.com/claude-code">Claude Code</a> i <a href="https://hyperframes.heygen.com">HyperFrames</a>.</sub>
</p>
