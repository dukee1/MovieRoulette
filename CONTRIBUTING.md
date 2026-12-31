# Contributing

Bug reports, ideas, translations and code are all welcome. For a large change, open an issue first so
we can agree on it before you spend time.

## Run it

You need Python 3.11 or newer.

```
pip install -r requirements.txt
python main.py
python -m unittest
```

To keep your own list and settings untouched, point the app to another folder with the
`MOVIE_ROULETTE_DATA` environment variable.

## Build the Windows .exe

Run `build.bat`. The file appears in `dist`. Pushing a tag such as `v1.0.0` makes GitHub Actions build it and attach it to a release.

## Where things are

| I want to change | File |
|---|---|
| Colors and fonts | `app/ui/theme.py` |
| Texts and translations | `locales/*.json` |
| Main screen, spin speed, tick rate | `app/ui/application.py` |
| The wheel itself | `app/ui/wheel.py` |
| Card of the picked movie | `app/ui/card.py` |
| Side menu | `app/ui/menu.py` |
| A window: add movies, my list, settings, key guide, language, confirmation | `app/ui/dialogs/` |
| How windows appear and disappear | `app/ui/transition.py` |
| Volume slider, hint about the key | `app/ui/volume.py`, `app/ui/key_notice.py` |
| Buttons, icons, rounded boxes, text | `app/ui/draw.py` |
| Text field, on/off switch | `app/ui/textbox.py`, `app/ui/switch.py` |
| Sounds, confetti | `app/ui/sound.py`, `app/ui/confetti.py` |
| Reading CSV, JSON and TXT | `app/core/importer.py` |
| List, history, removed movies | `app/core/library.py` |
| Saved settings and their defaults | `app/core/settings.py` |
| Requests to TMDB | `app/services/tmdb.py` |
| Links to Letterboxd, IMDb and YouTube | `app/services/links.py` |

`app/core` and `app/services` know nothing about the interface. Please keep it that way: it is what makes
them easy to test.

## How the interface works

Everything is drawn again on every frame. While drawing, `Painter.hit(area, action)` registers what is
clickable, and a click runs the topmost action under the pointer. Sizes are written for a 1440x900 screen
and scaled to the real one.

### Add a window

1. Create a file in `app/ui/dialogs/` with a class based on `Dialog` from `base.py`.
2. Override `title()` and `draw_body()`, and set `HEIGHT`.
3. Add it to `self.windows` in `manager.py` and open it with `app.open_dialog("name")`.

The frame, the close button and the animation come for free.

### Add a language

1. Copy `locales/en.json` to `locales/<code>.json` and translate the values, not the keys.
   Keep placeholders such as `{n}`.
2. Set `name` to the language's own name and `english` to its English name.
3. Add the code to `ORDER` in `app/core/i18n.py`, to `LANGUAGE_LABELS` in `app/ui/application.py` and to
   `LOCALE` in `app/services/tmdb.py`.
4. Check that all letters are visible. If JetBrains Mono lacks some, add the language to `MONO_FALLBACK`
   in `app/ui/theme.py`.

### Add a text

Add the key to every file in `locales/`; a test checks that none is missing.

## Pull requests

- One topic per pull request, with a screenshot if it changes how something looks.
- `python -m unittest` must pass. GitHub runs it for every pull request.
- Comments and commit messages are in English.
- Never commit your TMDB key or your lists.
