# omdb_client.py
from __future__ import annotations
import requests
from requests.exceptions import RequestException, Timeout
from typing import Any, Dict, List, Optional


class OmdbError(Exception):
    """Eget fel för OMDb-relaterade problem."""


class OmdbClient:
    def __init__(self, api_key: str, base_url: str, timeout_seconds: int = 8) -> None:
        self.api_key = api_key
        self.base_url = base_url
        self.timeout_seconds = timeout_seconds

    def _get(self, params: Dict[str, str]) -> Dict[str, Any]:
        if not self.api_key or "DIN_API" in self.api_key:
            raise OmdbError("API-nyckel saknas. Lägg in din nyckel i config.py.")

        full_params = {"apikey": self.api_key, **params}

        try:
            resp = requests.get(self.base_url, params=full_params, timeout=self.timeout_seconds)
            resp.raise_for_status()
            data = resp.json()
        except Timeout as e:
            raise OmdbError("Timeout: OMDb svarade inte i tid.") from e
        except RequestException as e:
            raise OmdbError(f"Nätverksfel vid anrop till OMDb: {e}") from e
        except ValueError as e:
            raise OmdbError("Kunde inte tolka JSON-svaret från OMDb.") from e

        # OMDb skickar ofta Response="False" och Error-text i JSON
        if data.get("Response") == "False":
            msg = data.get("Error", "Okänt fel från OMDb.")
            raise OmdbError(msg)

        return data

    def get_by_exact_title(self, title: str) -> Dict[str, Any]:
        # t = exakt titel
        return self._get({"t": title.strip()})

    def search_by_partial_title(self, query: str) -> List[Dict[str, Any]]:
        # s = sök (del av titel)
        data = self._get({"s": query.strip()})
        # data["Search"] är listan med träffar
        return data.get("Search", [])

    def get_by_imdb_id(self, imdb_id: str) -> Dict[str, Any]:
        return self._get({"i": imdb_id.strip()})
