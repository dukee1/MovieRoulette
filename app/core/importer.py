"""Reads lists from CSV (including the Letterboxd export), JSON and plain text."""
import csv
import io
import json
import re
from pathlib import Path

from app.core.library import make_movie

TITLE_KEYS = ("name", "title", "movie", "film", "назва")
YEAR_KEYS = ("year", "release year", "release_year", "рік")
URL_KEYS = ("letterboxd uri", "url", "uri", "link")
MAX_BYTES = 5_000_000


def parse_year(value):
    match = re.search(r"(18|19|20)\d\d", str(value or ""))
    return int(match.group()) if match else None


def parse_lines(text):
    """One movie per line, optional year in brackets: Beautiful Boy (2018)."""
    movies = []
    for line in text.splitlines():
        line = line.strip()
        match = re.fullmatch(r"(.+?)\s*\(((?:18|19|20)\d\d)\)", line)
        if match:
            movies.append(make_movie(match[1], int(match[2])))
        elif line:
            movies.append(make_movie(line))
    return movies


def from_record(record):
    lower = {str(k).strip().lower(): v for k, v in record.items() if k is not None}
    title = next((lower[k] for k in TITLE_KEYS if str(lower.get(k) or "").strip()), None)
    if title is None:
        return None
    year = next((parse_year(lower[k]) for k in YEAR_KEYS if lower.get(k)), None)
    url = next((lower[k] for k in URL_KEYS if str(lower.get(k) or "").startswith("https://")), None)
    tmdb_id = lower.get("tmdb_id") if isinstance(lower.get("tmdb_id"), int) else None
    return make_movie(title, year, url, tmdb_id, lower.get("kind") if tmdb_id else None)


def from_json(data):
    if isinstance(data, dict):
        data = data.get("movies") or data.get("films")
    if not isinstance(data, list):
        raise ValueError("JSON: expected a list of movies")
    movies = []
    for item in data:
        if isinstance(item, str) and item.strip():
            movies.append(make_movie(item))
        elif isinstance(item, dict) and (movie := from_record(item)):
            movies.append(movie)
    return movies


def from_csv(text):
    lines = text.splitlines()
    if not lines:
        return []
    delimiter = max(",;\t", key=lines[0].count)
    try:
        rows = list(csv.reader(io.StringIO(text), delimiter=delimiter))
    except csv.Error as error:
        raise ValueError(f"CSV: {error}") from error
    header = [cell.strip().lower() for cell in rows[0]]
    if any(key in header for key in TITLE_KEYS):
        records = (dict(zip(header, row)) for row in rows[1:])
        return [movie for record in records if (movie := from_record(record))]
    if len(header) == 1:        # just a column of titles without a header
        return [make_movie(row[0]) for row in rows if row and row[0].strip()]
    raise ValueError("CSV: no 'Name' or 'Title' column")


def load_file(path):
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("file is too large")
    text = path.read_text(encoding="utf-8-sig")
    suffix = path.suffix.lower()
    if suffix == ".json":
        movies = from_json(json.loads(text))
    elif suffix == ".csv":
        movies = from_csv(text)
    elif suffix == ".txt":
        movies = parse_lines(text)
    else:
        raise ValueError("only CSV, JSON or TXT")
    if not movies:
        raise ValueError("no movies found")
    return movies
