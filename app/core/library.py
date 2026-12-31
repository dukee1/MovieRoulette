"""Movies on the wheel, the history and the removed movies."""
from app.core.storage import load_json, save_json

HISTORY_LIMIT = 30


def make_movie(title, year=None, url=None, tmdb_id=None, kind=None):
    movie = {"title": str(title).strip()}
    for key, value in (("year", year), ("url", url), ("tmdb_id", tmdb_id), ("kind", kind)):
        if value:
            movie[key] = value
    return movie


def same_movie(a, b):
    """Same title; different years mean different movies."""
    if a["title"].casefold() != b["title"].casefold():
        return False
    return not (a.get("year") and b.get("year") and a["year"] != b["year"])


class Library:
    def __init__(self, folder):
        self.path = folder / "library.json"
        data = load_json(self.path, {})
        if not isinstance(data, dict):
            data = {}
        self.movies = data.get("movies", [])
        self.history = data.get("history", [])
        self.deleted = data.get("deleted", [])
        self.unsaved = False        # the last save failed and has to be repeated

    def save(self):
        """A failed write must not crash the app: the main loop tries again."""
        try:
            save_json(self.path, {"movies": self.movies, "history": self.history,
                                  "deleted": self.deleted})
            self.unsaved = False
        except OSError as error:
            print("library:", error)
            self.unsaved = True

    def add(self, new_movies, replace=False):
        """Adds movies without duplicates. Returns how many are new."""
        if replace:
            self.movies = []
        by_title = {}
        for movie in self.movies:
            by_title.setdefault(movie["title"].casefold(), []).append(movie)
        added = 0
        for movie in new_movies:
            bucket = by_title.setdefault(movie["title"].casefold(), [])
            twin = next((m for m in bucket if same_movie(m, movie)), None)
            if twin:
                for key, value in movie.items():     # fill in the year and links
                    twin.setdefault(key, value)
            else:
                copy = dict(movie)
                self.movies.append(copy)
                bucket.append(copy)
                added += 1
        self.save()
        return added

    def remember(self, movie):
        self.history = [m for m in self.history if not same_movie(m, movie)]
        self.history.insert(0, dict(movie))
        del self.history[HISTORY_LIMIT:]
        self.save()

    def remove(self, index):
        movie = self.movies.pop(index)
        self.deleted.insert(0, movie)
        self.save()
        return movie

    def clear_history(self):
        self.history = []
        self.save()

    def purge(self, index):
        """Erases a removed movie for good."""
        self.deleted.pop(index)
        self.save()

    def restore(self, index):
        movie = self.deleted.pop(index)
        if not any(same_movie(m, movie) for m in self.movies):
            self.movies.append(movie)
        self.save()
        return movie
