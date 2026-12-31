"""Links to Letterboxd, IMDb and YouTube."""
from urllib.parse import quote


def search_text(movie):
    return f"{movie['title']} {movie.get('year', '')}".strip()


def letterboxd(movie, info=None):
    if movie.get("url", "").startswith(("https://boxd.it/", "https://letterboxd.com/")):
        return movie["url"]
    if info and info.get("kind") == "movie":
        return f"https://letterboxd.com/tmdb/{info['tmdb_id']}"
    return f"https://letterboxd.com/search/{quote(movie['title'])}/"


def imdb(movie, info=None):
    if info and info.get("imdb_id"):
        return f"https://www.imdb.com/title/{info['imdb_id']}/"
    return f"https://www.imdb.com/find/?q={quote(search_text(movie))}"


def trailer(movie, info=None):
    if info and info.get("trailer"):
        return f"https://www.youtube.com/watch?v={quote(info['trailer'])}"
    return f"https://www.youtube.com/results?search_query={quote(search_text(movie) + ' trailer')}"
