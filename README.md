# Movie Roulette

A full-screen wheel that picks a movie from your watchlist.

Almost every day my girlfriend and I debated which movie to watch, and eventually we got tired of
spending 40 minutes picking one. We decided to choose at random from our watchlists, but I couldn't
find a decent online wheel that could handle hundreds of titles. So I built my own.
Hope this will help any of you solve a similar problem.

![A picked movie with its card](docs/card.jpg)

<details>
<summary>Side menu</summary>

![Side menu with history and removed movies](docs/menu.jpg)

</details>

<details>
<summary>Add movies menu</summary>

![Add movies menu](docs/add-movie.jpg)

</details>

## Features

- Import CSV (including the Letterboxd export), JSON or TXT lists, or type them in
- Poster, description, rating and trailer from TMDB (needs your own free API key)
- My list with search, history, removed movies with restore, ticking sound and confetti
- Built-in step-by-step guide for getting the TMDB key
- 7 interface languages

## Download

Get `MovieRoulette.exe` from the [latest release](https://github.com/dukee1/MovieRoulette/releases/latest).
No installation is needed. Windows may warn about an unknown publisher: press **More info → Run anyway**.

## Run from source

```
pip install -r requirements.txt
python main.py
```

## Keys

`Space` spins. `Esc` closes a window or menu, otherwise minimizes. Drag a list file into the window to import it.

## Your data

Lists, settings and the TMDB key are stored outside the project:
`%APPDATA%\MovieRoulette` (Windows), `~/Library/Application Support/MovieRoulette` (macOS),
`~/.config/movie-roulette` (Linux). The key is stored as plain text.

## Project layout

```
MovieRoulette/
├── app/
│   ├── core/                  # Logic without the interface
│   │   ├── i18n.py            # Translations, English when a text is missing
│   │   ├── importer.py        # Reading lists from CSV, JSON and TXT
│   │   ├── library.py         # Movies on the wheel, history and removed movies
│   │   ├── settings.py        # Language, volume, confetti and the TMDB key
│   │   └── storage.py         # Safe reading and writing of JSON
│   ├── services/              # Outside services
│   │   ├── links.py           # Links to Letterboxd, IMDb and YouTube
│   │   └── tmdb.py            # Movie data from TMDB
│   ├── ui/                    # Everything on the screen
│   │   ├── dialogs/           # Windows on top of the wheel
│   │   │   ├── add_movies.py  # Adding movies as a list or from a file
│   │   │   ├── base.py        # Frame, title and close button of every window
│   │   │   ├── confirm.py     # Question before something is erased
│   │   │   ├── help.py        # Guide for getting the TMDB key
│   │   │   ├── language.py    # List of languages
│   │   │   ├── manager.py     # Opening and closing windows
│   │   │   ├── my_list.py     # All movies, with search and removal
│   │   │   └── settings.py    # Confetti and the TMDB key
│   │   ├── application.py     # Main window, event loop and spinning
│   │   ├── card.py            # Card of the picked movie
│   │   ├── confetti.py        # Confetti from the bottom corners
│   │   ├── draw.py            # Drawing of text, buttons, icons and boxes
│   │   ├── key_notice.py      # Hint that the TMDB key is missing
│   │   ├── menu.py            # Side menu
│   │   ├── sound.py           # Ticks and the fanfare, generated in code
│   │   ├── switch.py          # On/off switch
│   │   ├── textbox.py         # Text field with selection and clipboard
│   │   ├── theme.py           # Colors and fonts
│   │   ├── transition.py      # Smooth appearance of windows
│   │   ├── volume.py          # Speaker button and volume slider
│   │   └── wheel.py           # The wheel itself
│   └── paths.py               # Where the app files and user data live
├── assets/
│   ├── fonts/                 # Montserrat, JetBrains Mono and Noto Sans Mono
│   ├── help/                  # Screenshots for the TMDB key guide
│   └── icons/                 # App icon and interface icons
├── docs/                      # Screenshots for this README
├── locales/                   # Interface texts, one JSON file per language
├── tests/
│   ├── helpers.py             # Shared by the tests
│   ├── test_importer.py       # Reading lists from files
│   ├── test_library.py        # List, history and saving
│   ├── test_services.py       # TMDB and links, without the network
│   ├── test_settings.py       # Settings and translations
│   └── test_ui.py             # Interface logic that needs no window
├── .github/                   # Issue and pull request templates, tests and .exe build
├── main.py                    # Entry point
├── build.bat                  # Builds the Windows .exe
├── requirements.txt           # Python libraries
├── CONTRIBUTING.md            # How to change the code or add a language
├── LICENSE                    # MIT license
└── THIRD_PARTY_LICENSES.txt   # Licenses of the bundled libraries
```

Want to fix something or add a language? See [CONTRIBUTING.md](CONTRIBUTING.md).

## Roadmap

Everything planned on the way to version 2.0. The order may change, and each update ships when it
is ready. Ideas are welcome in [issues](https://github.com/dukee1/MovieRoulette/issues).

### On the way to 2.0

- [ ] Automatic updates
- [ ] Display 5 items in the "Removed" section
- [ ] Enable dragging the scrollbar with the mouse
- [ ] Ready-made lists from TMDB, not only your own
- [ ] Confetti that matches the movie's genre, with popcorn and movie tickets when there is no TMDB key
- [ ] A button to clear the whole list
- [ ] Simpler minimize and close buttons
- [ ] Radio buttons for "Add to current list" and "Replace list" in the import window
- [ ] Light theme
- [ ] More dark and light themes, chosen in Settings
- [ ] Windowed mode, with Esc leaving full screen
- [ ] Elimination mode
- [ ] Builds for macOS and Linux

### Help wanted

- [ ] Kazakh texts checked by a native speaker
- [ ] Tajik texts checked by a native speaker

<details>
<summary>Already done</summary>

- [x] Import from CSV (including the Letterboxd export), JSON and TXT, or typing a list in
- [x] Movie card with poster, description, rating and trailer from TMDB
- [x] Links to Letterboxd and IMDb
- [x] My list with search
- [x] History and removed movies with restore
- [x] Ticking sound with volume control, and confetti
- [x] Step-by-step guide for getting the TMDB key
- [x] 7 interface languages

</details>

## Credits

Created by [Ivan Yermak](https://github.com/dukee1).
Inspired by [Yaryna Synelnykova](https://github.com/s-yaryna).

This product uses the TMDB API but is not endorsed or certified by TMDB.
Fonts: Montserrat, JetBrains Mono and Noto Sans Mono (SIL Open Font License, see `assets/fonts`).
Icons are based on Lucide (ISC License, see `assets/icons`).
The GitHub mark belongs to GitHub and is used only as a link to profiles.
MIT license covers the code.
Licenses of the bundled libraries are in [THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt).