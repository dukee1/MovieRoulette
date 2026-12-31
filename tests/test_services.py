"""TMDB and links. No test uses the network."""
import json
import unittest

from app.services import links, tmdb


class ServicesTests(unittest.TestCase):
    def test_tmdb_choice(self):
        def item(i, year, votes):
            return {"id": i, "media_type": "movie", "title": "T",
                    "release_date": f"{year}-01-01", "vote_count": votes}
        items = [item(1, 2010, 500), item(2, 2018, 900)]
        self.assertEqual(tmdb.choose(items, "T", 2018)[0]["id"], 2)
        self.assertEqual(len(tmdb.choose(items, "T")[1]), 2)
        self.assertEqual(tmdb.choose([item(1, 2000, 5000), item(2, 2001, 3)], "T")[0]["id"], 1)
        self.assertEqual(tmdb.choose([], "T"), (None, None))

    def test_tmdb_lookup_without_network(self):
        def fake(url, headers=None):
            if "/search/multi" in url:
                return json.dumps({"results": [{"id": 7, "media_type": "movie", "title": "A",
                                                "vote_count": 10}]}).encode()
            if "image.tmdb.org" in url:
                return b"poster"
            return json.dumps({"release_date": "1999-01-01", "genres": [{"name": "Drama"}],
                               "runtime": 90, "overview": "x", "poster_path": "/p.jpg",
                               "vote_average": 7.5, "vote_count": 10,
                               "external_ids": {"imdb_id": "tt7"},
                               "credits": {"crew": [{"job": "Director", "name": "D"}]},
                               "videos": {"results": [{"site": "YouTube", "type": "Trailer",
                                                       "key": "k", "iso_639_1": "en"}]}}).encode()
        original, tmdb.download = tmdb.download, fake
        try:
            info = tmdb.lookup("key", {"title": "A"}, "uk")["info"]
        finally:
            tmdb.download = original
        self.assertEqual((info["year"], info["imdb_id"], info["trailer"], info["poster"]),
                         (1999, "tt7", "k", b"poster"))
        self.assertEqual(info["director"], "D")

    def test_missing_genre_names_are_skipped(self):
        data = {"genres": [{"name": None}, {"name": "Drama"}, {}], "created_by": [{"name": None}]}
        original, tmdb.download = tmdb.download, lambda url, headers=None: json.dumps(data).encode()
        try:
            info = tmdb.details("key", 1, "tv", "en")
        finally:
            tmdb.download = original
        self.assertEqual((info["genres"], info["director"]), ("Drama", ""))

    def test_links(self):
        self.assertEqual(links.letterboxd({"title": "A", "url": "https://boxd.it/1"}),
                         "https://boxd.it/1")
        self.assertIn("/tmdb/5", links.letterboxd({"title": "A"}, {"kind": "movie", "tmdb_id": 5}))
