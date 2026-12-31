
import re
import requests
import streamlit as st


TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_URL = "https://image.tmdb.org/t/p/w500"


def get_api_key():
    """Read the TMDB API key from Streamlit Secrets."""
    try:
        return str(st.secrets.get("TMDB_API_KEY", "")).strip()
    except Exception:
        return ""


def split_movie_title(title):
    """Separate a movie title from its trailing release year."""
    if not title:
        return "", None

    title = str(title).strip()
    match = re.search(r"\((\d{4})\)\s*$", title)

    if match:
        year = int(match.group(1))
        clean_title = title[:match.start()].strip()
        return clean_title, year

    return title, None


@st.cache_data(ttl=3600, show_spinner=False)
def _search_movie_cached(title, year, api_key):
    """Search TMDB and select the most relevant movie."""

    if not api_key or not title:
        return None

    try:
        params = {
            "api_key": api_key,
            "query": title,
            "include_adult": False,
            "page": 1,
        }

        if year:
            params["primary_release_year"] = year

        response = requests.get(
            f"{TMDB_BASE_URL}/search/movie",
            params=params,
            timeout=15,
        )

        response.raise_for_status()
        results = response.json().get("results", [])

        if not results and year:
            params.pop("primary_release_year", None)

            response = requests.get(
                f"{TMDB_BASE_URL}/search/movie",
                params=params,
                timeout=15,
            )

            response.raise_for_status()
            results = response.json().get("results", [])

        if not results:
            return None

        normalized_title = title.strip().lower()

        def result_score(movie):
            movie_title = movie.get("title", "").strip().lower()
            original_title = movie.get("original_title", "").strip().lower()

            release_date = movie.get("release_date", "")
            result_year = None

            if release_date and len(release_date) >= 4:
                try:
                    result_year = int(release_date[:4])
                except ValueError:
                    pass

            exact_title = (
                movie_title == normalized_title
                or original_title == normalized_title
            )

            year_match = year is None or result_year == year

            return (
                not exact_title,
                not year_match,
                not bool(movie.get("poster_path")),
                -float(movie.get("popularity", 0) or 0),
            )

        results.sort(key=result_score)
        return results[0]

    except (requests.RequestException, ValueError, TypeError):
        return None


def search_movie(title):
    """Find a movie on TMDB using its title and optional year."""

    api_key = get_api_key()

    if not api_key or not title:
        return None

    clean_title, year = split_movie_title(title)

    return _search_movie_cached(clean_title, year, api_key)


@st.cache_data(ttl=3600, show_spinner=False)
def _get_movie_details_cached(movie_id, api_key):
    """Retrieve movie details, including cast and crew."""

    if not api_key or not movie_id:
        return None

    try:
        response = requests.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}",
            params={
                "api_key": api_key,
                "append_to_response": "credits",
            },
            timeout=15,
        )

        response.raise_for_status()
        return response.json()

    except (requests.RequestException, ValueError):
        return None


def get_movie_details(movie_id):
    """Retrieve full movie details."""

    api_key = get_api_key()

    if not api_key or not movie_id:
        return None

    return _get_movie_details_cached(movie_id, api_key)


@st.cache_data(ttl=21600, show_spinner=False)
def _get_watch_providers_cached(movie_id, region, api_key):
    """
    Retrieve streaming availability for a movie.

    TMDB returns provider categories such as:
    flatrate, free, ads, rent and buy.
    """

    if not api_key or not movie_id:
        return {}

    try:
        response = requests.get(
            f"{TMDB_BASE_URL}/movie/{movie_id}/watch/providers",
            params={"api_key": api_key},
            timeout=15,
        )

        response.raise_for_status()

        results = response.json().get("results", {})

        return results.get(region.upper(), {}) or {}

    except (requests.RequestException, ValueError, TypeError):
        return {}


def get_watch_providers(movie_id, region="IN"):
    """
    Get OTT providers for a movie in the requested region.

    India is the default region.
    """

    api_key = get_api_key()

    if not api_key or not movie_id:
        return {}

    region = str(region or "IN").strip().upper()

    if len(region) != 2:
        region = "IN"

    return _get_watch_providers_cached(
        movie_id,
        region,
        api_key,
    )


def get_movie_watch_providers(title, region="IN"):
    """Find a movie and retrieve its regional OTT availability."""

    movie = search_movie(title)

    if not movie:
        return {}

    movie_id = movie.get("id")

    if not movie_id:
        return {}

    return get_watch_providers(movie_id, region)


def get_poster_url(poster_path):
    """Build a TMDB poster URL."""

    if not poster_path:
        return None

    return f"{TMDB_IMAGE_URL}{poster_path}"


def get_movie_metadata(title):
    """Search for a movie and return its metadata."""
    return search_movie(title)


def get_full_movie_details(title):
    """Search for a movie and retrieve complete details."""

    movie = search_movie(title)

    if not movie:
        return None

    movie_id = movie.get("id")

    if not movie_id:
        return None

    return get_movie_details(movie_id)
