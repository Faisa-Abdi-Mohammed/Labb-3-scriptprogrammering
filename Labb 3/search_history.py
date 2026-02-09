# history.py
from __future__ import annotations
import json
import os
from typing import Any, Dict, List


class SearchHistory:
    def __init__(self, filepath: str, limit: int = 5) -> None:
        self.filepath = filepath
        self.limit = limit

    def load(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.filepath):
            return []
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return data
            return []
        except (OSError, json.JSONDecodeError):
            # Om filen är trasig: börja om
            return []

    def save(self, items: List[Dict[str, Any]]) -> None:
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)

    def add_exact_search_result(self, movie_data: Dict[str, Any]) -> None:
        items = self.load()

        entry = {
            "Title": movie_data.get("Title"),
            "Year": movie_data.get("Year"),
            "imdbID": movie_data.get("imdbID"),
            "Type": movie_data.get("Type"),
        }

        # Undvik duplicat: om samma imdbID redan finns, ta bort den och lägg först
        imdb_id = entry.get("imdbID")
        if imdb_id:
            items = [x for x in items if x.get("imdbID") != imdb_id]

        items.insert(0, entry)
        items = items[: self.limit]

        self.save(items)
