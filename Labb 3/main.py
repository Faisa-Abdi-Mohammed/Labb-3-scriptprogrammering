# main.py
from __future__ import annotations
from typing import Any, Dict, List, Optional

from config import OMDB_API_KEY, BASE_URL, HISTORY_FILE, HISTORY_LIMIT, TIMEOUT_SECONDS
from omdb_client import OmdbClient, OmdbError
from search_history import SearchHistory


def print_movie_brief(movie: Dict[str, Any]) -> None:
    # Kort info (du kan lägga till mer)
    title = movie.get("Title", "Okänd titel")
    year = movie.get("Year", "Okänt år")
    mtype = movie.get("Type", "Okänd typ")
    imdb_id = movie.get("imdbID", "-")
    print(f"- {title} ({year}) [{mtype}] imdbID: {imdb_id}")


def print_movie_details(movie: Dict[str, Any]) -> None:
    # Lite mer info
    print("\n=== FILMINFO ===")
    print(f"Titel:     {movie.get('Title')}")
    print(f"År:        {movie.get('Year')}")
    print(f"Typ:       {movie.get('Type')}")
    print(f"IMDB ID:   {movie.get('imdbID')}")
    print(f"Regissör:  {movie.get('Director')}")
    print(f"Skådisar:  {movie.get('Actors')}")
    print(f"Genre:     {movie.get('Genre')}")
    print(f"IMDB-betyg:{movie.get('imdbRating')}")
    print(f"Handling:  {movie.get('Plot')}")
    print("=============\n")


def choose_from_search_results(results: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not results:
        return None

    print("\nSökresultat:")
    for i, movie in enumerate(results, start=1):
        title = movie.get("Title", "Okänd titel")
        year = movie.get("Year", "Okänt år")
        mtype = movie.get("Type", "Okänd typ")
        print(f"{i}. {title} ({year}) [{mtype}]")

    print("0. Avbryt")
    while True:
        choice_str = input("Välj en film för mer info (0 för avbryt): ").strip()
        if not choice_str.isdigit():
            print("Skriv en siffra.")
            continue

        choice = int(choice_str)
        if choice == 0:
            return None
        if 1 <= choice <= len(results):
            return results[choice - 1]

        print("Ogiltigt val, försök igen.")


def menu() -> None:
    client = OmdbClient(OMDB_API_KEY, BASE_URL, timeout_seconds=TIMEOUT_SECONDS)
    history = SearchHistory(HISTORY_FILE, limit=HISTORY_LIMIT)

    while True:
        print("==== MENY ====")
        print("1. Sök film via exakt titel (t)")
        print("2. Sök film via del av titel (s)")
        print("3. Visa sökhistorik (endast exakt titel)")
        print("4. Avsluta")
        choice = input("Välj (1-4): ").strip()

        if choice == "1":
            title = input("Skriv exakt filmtitel: ").strip()
            if not title:
                print("Du måste skriva en titel.")
                continue

            try:
                movie = client.get_by_exact_title(title)
                print_movie_details(movie)
                history.add_exact_search_result(movie)
            except OmdbError as e:
                print(f"Fel: {e}")

        elif choice == "2":
            query = input("Skriv ett sökord (del av titel): ").strip()
            if not query:
                print("Du måste skriva ett sökord.")
                continue

            try:
                results = client.search_by_partial_title(query)
                if not results:
                    print("Inga resultat.")
                    continue

                # Visa kort info för alla
                print("\nTräffar:")
                for m in results:
                    print_movie_brief(m)

                # Extra: låt användaren välja en film för mer info
                selected = choose_from_search_results(results)
                if selected:
                    imdb_id = selected.get("imdbID")
                    if imdb_id:
                        details = client.get_by_imdb_id(imdb_id)
                        print_movie_details(details)
                    else:
                        print("Kunde inte hämta mer info (saknar imdbID).")

            except OmdbError as e:
                print(f"Fel: {e}")

        elif choice == "3":
            items = history.load()
            if not items:
                print("Historiken är tom.")
                continue

            print("\n=== SÖKHISTORIK (senaste) ===")
            for entry in items:
                title = entry.get("Title", "Okänd titel")
                year = entry.get("Year", "Okänt år")
                imdb_id = entry.get("imdbID", "-")
                mtype = entry.get("Type", "-")
                print(f"- {title} ({year}) [{mtype}] imdbID: {imdb_id}")
            print("============================\n")

        elif choice == "4":
            print("Avslutar programmet. Hej då!")
            break

        else:
            print("Ogiltigt val. Välj 1-4.")


if __name__ == "__main__":
    menu()
