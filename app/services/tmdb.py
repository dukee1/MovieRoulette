"""Movie data from TMDB (themoviedb.org). Runs in a background thread."""
import json
import queue
import threading
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.themoviedb.org/3"
IMAGES = "https://image.tmdb.org/t/p/w342"
LOCALE = {"en": "en-US", "uk": "uk-UA", "tg": "tg-TJ", "kk": "kk-KZ",
          "cs": "cs-CZ", "pl": "pl-PL", "de": "de-DE"}


class TmdbError(Exception):
    def __init__(self, code):
        super().__init__(code)
        self.code = code        # key of a text in locales


def download(url, headers=None):
    request = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        raise TmdbError("bad_key" if error.code == 401 else
                        "not_found" if error.code == 404 else "network_error") from error
    except (OSError, ValueError) as error:
        raise TmdbError("network_error") from error


def api(key, path, **params):
    headers = {}
    if key.startswith("eyJ"):           # the long "Read Access Token"
        headers["Authorization"] = f"Bearer {key}"
    else:
        params["api_key"] = key
    return json.loads(download(f"{API}{path}?{urllib.parse.urlencode(params)}", headers))


def year_of(item):
    date = item.get("release_date") or item.get("first_air_date") or ""
    return int(date[:4]) if date[:4].isdigit() else None


def choose(results, title, year=None):
    """Returns (match, None), (None, options) or (None, None)."""
    found = [r for r in results if r.get("media_type") in ("movie", "tv")]
    wanted = title.casefold()

    def exact(item):
        return wanted in {str(item.get(k, "")).casefold()
                          for k in ("title", "name", "original_title", "original_name")}

    matches = [r for r in found if exact(r)] or found
    if year:
        close = [r for r in matches if year_of(r) and abs(year_of(r) - year) <= 1]
        close.sort(key=lambda r: (year_of(r) != year, -r.get("vote_count", 0)))
        return (close[0], None) if close else (None, matches[:4] or None)
    matches.sort(key=lambda r: -r.get("vote_count", 0))
    if not matches:
        return None, None
    # one is clearly better known than the rest: do not ask
    if len(matches) == 1 or (exact(matches[0]) and matches[0].get("vote_count", 0)
                             >= 10 * max(1, matches[1].get("vote_count", 0))):
        return matches[0], None
    return None, matches[:4]


def director_of(data, kind):
    """Director of a movie, or creator of a series."""
    if kind == "tv":
        people = data.get("created_by", [])
    else:
        people = [p for p in data.get("credits", {}).get("crew", []) if p.get("job") == "Director"]
    return ", ".join([p["name"] for p in people if p.get("name")][:2])


def details(key, tmdb_id, kind, language):
    locale = LOCALE.get(language, "en-US")
    data = api(key, f"/{kind}/{int(tmdb_id)}", language=locale,
               append_to_response="videos,external_ids,credits",
               include_video_language=f"{locale[:2]},en,null")
    overview = data.get("overview")
    if not overview and locale != "en-US":
        overview = api(key, f"/{kind}/{int(tmdb_id)}", language="en-US").get("overview")
    videos = [v for v in data.get("videos", {}).get("results", [])
              if v.get("site") == "YouTube" and v.get("type") == "Trailer"]
    videos.sort(key=lambda v: (v.get("iso_639_1") != locale[:2], not v.get("official")))
    runtime = data.get("runtime") or next(iter(data.get("episode_run_time") or []), None)
    poster = None
    if data.get("poster_path"):
        try:
            poster = download(IMAGES + data["poster_path"])
        except TmdbError:
            pass
    return {
        "tmdb_id": int(tmdb_id), "kind": kind, "year": year_of(data),
        "genres": ", ".join([g["name"] for g in data.get("genres") or [] if g.get("name")][:3]),
        "runtime": runtime, "overview": overview, "director": director_of(data, kind),
        "rating": data.get("vote_average") if data.get("vote_count") else None,
        "imdb_id": data.get("external_ids", {}).get("imdb_id") or data.get("imdb_id"),
        "trailer": videos[0]["key"] if videos else None, "poster": poster,
    }


def lookup(key, movie, language):
    if movie.get("tmdb_id"):
        return {"info": details(key, movie["tmdb_id"], movie.get("kind", "movie"), language)}
    results = api(key, "/search/multi", query=movie["title"], language="en-US").get("results", [])
    match, options = choose(results, movie["title"], movie.get("year"))
    if match:
        return {"info": details(key, match["id"], match["media_type"], language)}
    if options:
        return {"options": [{"tmdb_id": o["id"], "kind": o["media_type"], "year": year_of(o),
                             "title": o.get("title") or o.get("name", "")} for o in options]}
    return {"error": "not_found"}


class Fetcher:
    """Runs requests in threads; the main loop collects the answers with poll()."""

    def __init__(self):
        self.results = queue.Queue()
        self.ticket = 0

    def request(self, key, movie, language):
        self.ticket += 1
        ticket, movie = self.ticket, dict(movie)

        def work():
            try:
                answer = lookup(key, movie, language)
            except TmdbError as error:
                answer = {"error": error.code}
            except Exception as error:      # an unexpected answer must not crash the app
                print("TMDB:", type(error).__name__, error)
                answer = {"error": "network_error"}
            self.results.put((ticket, answer))

        threading.Thread(target=work, daemon=True).start()

    def cancel(self):
        self.ticket += 1

    def poll(self):
        while not self.results.empty():
            ticket, answer = self.results.get()
            if ticket == self.ticket:       # ignore outdated answers
                return answer
        return None
