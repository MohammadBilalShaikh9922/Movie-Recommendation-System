
import requests
import streamlit as st


TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_URL = "https://image.tmdb.org/t/p/w500"


def get_api_key():
    """Read the TMDB API key from Streamlit Secrets."""
    try:
        return st.secrets.get("TMDB_API_KEY", "")
    except Exception:
        return ""


@st.cache_data(ttl=3600, show_spinner=False)
def search_movie(title):
    """Find a movie on TMDB using its title."""
    api_key = get_api_key()

    if not api_key or not title:
        return None

    try:
        response = requests.get(
            f"{TMDB_BASE_URL}/search/movie",
            params={
                "api_key": api_key,
                "query": title,
                "include_adult": False,
                "page": 1,
            },
            timeout=12,
        )
        response.raise_for_status()

        results = response.json().get("results", [])

        if not results:
            return None

        # Prefer a result with a matching title.
        normalized_title = title.strip().lower()
        results.sort(
            key=lambda item: (
                item.get("title", "").strip().lower() != normalized_title,
                not bool(item.get("poster_path")),
            )
        )

        return results[0]

    except (requests.RequestException, ValueError):
        return None


@st.cache_data(ttl=3600, show_spinner=False)
def get_movie_details(movie_id):
    """Retrieve full movie details from TMDB."""
    api_key = get_api_key()

    if not api_key or not movie_id:
        return None

    try:
        response = requests.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}",
            params={"api_key": api_key},
            timeout=12,
        )
        response.raise_for_status()

        return response.json()

    except (requests.RequestException, ValueError):
        return None


def get_poster_url(poster_path):
    """Build a TMDB poster URL."""
    if not poster_path:
        return None

    return f"{TMDB_IMAGE_URL}{poster_path}"


def get_movie_metadata(title):
    """Search for a movie and return its TMDB metadata."""
    return search_movie(title)


def get_full_movie_details(title):
    """Search for a movie and retrieve its complete details."""
    movie = search_movie(title)

    if not movie:
        return None

    return get_movie_details(movie.get("id"))
