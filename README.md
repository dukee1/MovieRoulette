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
main.py            entry point
app/core           library, import, settings, translations
app/services       TMDB and external links
app/ui             main screen, wheel, card, menu and drawing
app/ui/dialogs     windows, one file each
assets             fonts, icons and the key guide screenshots
locales            interface texts
tests              unit tests
```

Want to fix something or add a language? See [CONTRIBUTING.md](CONTRIBUTING.md).

## Roadmap

Everything planned on the way to version 2.0. The order may change, and each update ships when it
is ready. Ideas are welcome in [issues](https://github.com/dukee1/MovieRoulette/issues).

### On the way to 2.0

- [ ] Automatic updates
- [ ] Ready-made lists from TMDB, not only your own
- [ ] Confetti that matches the movie's genre, with popcorn and movie tickets when there is no TMDB key
- [ ] A button to clear the whole list
- [ ] Simpler minimize and close buttons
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