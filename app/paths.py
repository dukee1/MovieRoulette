"""Where the app files and the user's data live."""
import os
import sys
from pathlib import Path

# a built .exe unpacks its resources into the temporary folder sys._MEIPASS
ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
ASSETS = ROOT / "assets"
LOCALES = ROOT / "locales"


def data_dir():
    """Folder for the list and settings: they must survive restarts and updates."""
    custom = os.environ.get("MOVIE_ROULETTE_DATA")
    if custom:
        folder = Path(custom)
    elif sys.platform == "win32":
        folder = Path(os.environ.get("APPDATA", Path.home())) / "MovieRoulette"
    elif sys.platform == "darwin":
        folder = Path.home() / "Library" / "Application Support" / "MovieRoulette"
    else:
        folder = Path.home() / ".config" / "movie-roulette"
    folder.mkdir(parents=True, exist_ok=True)
    return folder
