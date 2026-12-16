<p align="center">
  <img src="brand/logo/logo.svg" width="140" alt="Logo Szyman Reels Studio">
</p>

<h1 align="center">Szyman Reels Studio</h1>

<p align="center">
  <b>Twórz pionowe rolki 9:16 w Codexie lub Claude Code.</b><br>
  Sceny powstają w HTML i Three.js, animacje w GSAP, a HyperFrames renderuje film klatka po klatce.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencja-MIT-E1306C?style=flat-square" alt="Licencja MIT"></a>
  <a href="https://hyperframes.heygen.com"><img src="https://img.shields.io/badge/HyperFrames-0.10.46-F56040?style=flat-square" alt="HyperFrames 0.10.46"></a>
  <img src="https://img.shields.io/badge/node-20%2B-FCAF45?style=flat-square" alt="Node.js 20 lub nowszy">
  <img src="https://img.shields.io/badge/python-3.12-C13584?style=flat-square" alt="Python 3.12">
  <a href="https://github.com/openai/codex"><img src="https://img.shields.io/badge/Codex-gotowe-10826A?style=flat-square" alt="Gotowe do pracy z Codexem"></a>
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Claude_Code-gotowe-5851DB?style=flat-square" alt="Gotowe do pracy z Claude Code"></a>
</p>

<p align="center">
  <a href="#szybki-start">Szybki start</a> ·
  <a href="#jak-powstaje-rolka">Jak powstaje rolka</a> ·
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

**Masz już repozytorium na dysku?** Otwórz katalog `szyman-reel-studio/` w [Codexie](https://github.com/openai/codex)
lub uruchom w nim polecenie `codex`. Pięć umiejętności `szyman-*` jest od razu dostępnych.
Możesz opisać zadanie po polsku lub wpisać nazwę umiejętności, np. `$szyman-reel-script`.

```text
$szyman-reel-script Zaproponuj pomysł i plan 30-sekundowej rolki o tym, jak działa ekran dotykowy.
```

**Przygotowujesz studio do pierwszego renderowania?** Wykonaj [instalację ręczną](#instalacja-ręczna)
lub otwórz Codexa albo [Claude Code](https://claude.com/claude-code) w katalogu, w którym chcesz
umieścić repozytorium, i wklej poniższe polecenie.

```text
Przygotuj Szyman Reels Studio do pierwszego uruchomienia.

1. Sprawdź, czy mam Git, Node.js 20 lub nowszy, Pythona 3.12 oraz ffmpeg i ffprobe w PATH.
   Jeśli czegoś brakuje, podaj polecenie instalacji dla mojego systemu i poczekaj.
2. Wykonaj git clone https://github.com/MatSzyman/szyman-reel-studio.git i przejdź do szyman-reel-studio/.
   Przeczytaj AGENTS.md, CLAUDE.md, reels/CLAUDE.md oraz README.md.
3. W Codexie sprawdź pięć umiejętności szyman-* w .agents/skills/. Jeśli brakuje zewnętrznych
   umiejętności HyperFrames i GSAP, użyj npm run setup:codex. W Claude Code użyj npm run setup.
4. Utwórz środowisko .venv w katalogu projektu i zainstaluj w nim pakiety z requirements.txt.
   Zanim zainstalujesz requirements-voice.txt, zapytaj mnie o zgodę. Pakiety do obróbki głosu
   (m.in. torch i faster-whisper) zajmują kilka GB.
5. Uruchom kolejno npx --yes hyperframes@0.10.46 browser ensure i npx --yes hyperframes@0.10.46 doctor.
6. Podsumuj, co udało się zainstalować, co się nie powiodło i które opcjonalne testy pominięto.
   Nie rozpoczynaj pracy nad filmem ani nie twórz commitów.
7. Przypomnij mi o ponownym uruchomieniu agenta w katalogu szyman-reel-studio/.
```

> [!IMPORTANT]
> Po instalacji uruchom agenta ponownie w katalogu `szyman-reel-studio/`, aby wczytał zasady i umiejętności studia.

## Jak powstaje rolka

```mermaid
flowchart LR
    A["Pomysł lub<br>przykładowa rolka"] --> B["Scenariusz<br>i nagranie głosu"]
    B --> C["Projekt HyperFrames<br>reels/slug/hf/"]
    C --> D["Plansza z kluczowymi<br>kadrami"]
    D -->|Akceptacja| E["Gotowy film<br>MP4"]
    D -.->|Poprawki| C
```

Uruchom agenta w katalogu głównym projektu. Na początek możesz wkleić takie polecenie.

```text
Przygotuj 30-sekundową rolkę po polsku o tym, dlaczego na nagraniach słyszymy własny głos inaczej.
Zaproponuj pierwsze zdanie, plan scen i źródła. Zanim napiszesz tekst dla lektora, poczekaj na moją akceptację.
```

Każda rolka ma własny katalog `reels/<slug>/`. Zamiast `<slug>` wpisz krótką nazwę, np. `wlasny-glos`.
Agent zaczyna pracę nad animacją od `/hyperframes` i tworzy projekt w podkatalogu `hf/`.
Po przygotowaniu wszystkich scen pokazuje jedną planszę z kadrami ze scen i przejść.
Po Twojej akceptacji renderuje film raz, zapisuje go w `out/` i podaje ścieżkę oraz czas trwania.

Jeśli chcesz samodzielnie wyrenderować gotowy projekt, uruchom poniższe polecenie w katalogu `hf/` danej rolki.
Możesz zmienić nazwę pliku `rolka.mp4`.

```sh
npx hyperframes render --browser-gpu --quality delivery --crf 16 -w 4 -o ../out/rolka.mp4
```

> [!TIP]
> Przy 60 kl./s najpierw wyrenderuj plik wzorcowy z minimalną utratą jakości, a następnie zakoduj go w 10-bitowym HEVC.
> Polecenia znajdziesz w sekcji [HyperFrames](reels/CLAUDE.md#hyperframes).

## Umiejętności agenta

Umiejętności to zestawy instrukcji, które agent dobiera do zadania. Swoje zadanie możesz opisać po polsku.
Źródła umiejętności studia znajdziesz w [`.agents/skills/`](.agents/skills/). Codex czyta je bezpośrednio.
Zasady ich doboru i łączenia opisuje [AGENTS.md](AGENTS.md).

| Umiejętność | Co robi |
|---|---|
| [`szyman-reel-script`](.agents/skills/szyman-reel-script/SKILL.md) | Proponuje pomysł i plan rolki edukacyjnej, a następnie pisze polski tekst dla lektora, podaje źródła i przygotowuje wersję do syntezy mowy. |
| [`szyman-style-copy`](.agents/skills/szyman-style-copy/SKILL.md) | Analizuje montaż przykładowej rolki z Instagrama lub z pliku za pomocą `npx hyperframes measure`. Tworzy film w tym stylu z Twoich zdjęć, ujęć i tekstów. |
| [`szyman-karaoke-captions`](.agents/skills/szyman-karaoke-captions/SKILL.md) | Wtapia w obraz napisy, które podświetlają kolejne słowa w rytm wypowiedzi. |
| [`szyman-speaker-split`](.agents/skills/szyman-speaker-split/SKILL.md) | Rozpoznaje, kiedy mówi każda z osób. Pozwala wyciszyć wybranego rozmówcę lub zostawić tylko jego głos. |
| [`szyman-revoice-merge`](.agents/skills/szyman-revoice-merge/SKILL.md) | Wstawia do oryginalnego dialogu nową wersję wypowiedzi, np. nagranie przetworzone w ElevenLabs. |

<details>
<summary><b>Umiejętności zewnętrzne i ich źródła</b></summary>

Skrypt [`tools/install-skills.mjs`](tools/install-skills.mjs) pobiera najnowsze wersje umiejętności zewnętrznych
i zapisuje informacje o nich w `skills-lock.json`. Każdy zestaw zachowuje licencję swojego repozytorium.

- `npm run setup:codex` pobiera zewnętrzne umiejętności dla Codexa do `.agents/skills/`. Git je ignoruje.
  Pięć katalogów `szyman-*` jest częścią repozytorium i nie wymaga tego kroku.
- `npm run setup` instaluje zewnętrzne umiejętności dla Claude Code i kopiuje `szyman-*` do `.claude/skills/`.
  Po edycji źródeł w `.agents/skills/` ponów tę komendę, jeśli korzystasz też z Claude Code.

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
| [`tools/lib/`](tools/lib/) | Lokalna kopia biblioteki GSAP, którą narzędzia kopiują do projektów |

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

Potrzebujesz Gita, Node.js w wersji 20 lub nowszej z npm i npx, Pythona 3.12 oraz programów
`ffmpeg` i `ffprobe` dostępnych w zmiennej `PATH`.

### 1. Pobierz projekt i zainstaluj umiejętności

Jeśli repozytorium jest już na dysku, otwórz terminal w jego katalogu głównym i pomiń poniższe dwa polecenia.

```sh
git clone https://github.com/MatSzyman/szyman-reel-studio.git
cd szyman-reel-studio
```

W Codexie możesz już korzystać z pięciu umiejętności studia. Do tworzenia animacji potrzebujesz też
zewnętrznych umiejętności HyperFrames i GSAP. Jeśli masz je już dostępne w Codexie, pomiń ich instalację.

| Agent | Polecenie | Co instaluje |
|---|---|---|
| Codex | `npm run setup:codex` | Zewnętrzne umiejętności |
| Claude Code | `npm run setup` | Zewnętrzne umiejętności i lokalne kopie umiejętności studia |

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

Uruchom ponownie agenta w katalogu głównym projektu. Możesz teraz [zacząć pracę nad rolką](#jak-powstaje-rolka).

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
