# ============================================================
# CINEMATCH AI
# PREMIUM MOVIE DISCOVERY PLATFORM
# Version 4.5 - Multi-Genre Discovery & UI Restoration
# ============================================================

import html
import math
import random
import re
from pathlib import Path

import pandas as pd
import streamlit as st

from movie_recommender import MovieRecommender
from tmdb_ui import (
    render_movie_details,
    render_movie_details_dialog,
    render_movie_poster,
)
from tmdb_client import get_movie_watch_providers


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CineMatch AI | Discover Your Next Story",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# DESIGN SYSTEM
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #080a10;
    --panel: #111724;
    --gold: #e9b44c;
    --gold-light: #ffd477;
    --text: #f5f6fa;
    --muted: #929caf;
}

.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, rgba(233,180,76,.09), transparent 35%),
        radial-gradient(ellipse at 90% 20%, rgba(85,110,190,.10), transparent 35%),
        var(--bg);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--text) !important;
}

p, label, span {
    font-family: 'DM Sans', sans-serif;
}

/* Hide sidebar */
[data-testid="stSidebar"] {
    display: none;
}

/* ============================================================
   TOP NAVIGATION
   ============================================================ */

.top-navigation-brand {
    color: #f8f8fb;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 23px;
    font-weight: 800;
    letter-spacing: -.8px;
    white-space: nowrap;
    line-height: 1.05;
    padding: 3px 0;
}

.top-navigation-brand span {
    color: var(--gold-light);
    text-shadow: 0 0 22px rgba(233,180,76,.24);
}

.top-navigation-caption {
    color: #7f8ba0;
    font-size: 8px;
    font-weight: 700;
    letter-spacing: 2.2px;
    margin-top: 7px;
}

div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) {
    align-items: center;
    gap: 20px;
    padding: 15px 20px;
    margin: 0 0 22px 0;
    border: 1px solid rgba(233,180,76,.24);
    border-radius: 19px;
    background:
        linear-gradient(115deg, rgba(25,32,46,.97), rgba(13,19,29,.96));
    box-shadow:
        0 14px 42px rgba(0,0,0,.28),
        inset 0 1px 0 rgba(255,255,255,.045);
    position: relative;
}

div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand):after {
    content: "";
    position: absolute;
    left: 22px;
    right: 22px;
    bottom: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(233,180,76,.45), transparent);
    pointer-events: none;
}

div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) > div {
    min-width: 0;
}

div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) div[role="radiogroup"] {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 6px;
    flex-wrap: wrap;
}

div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) div[role="radiogroup"] label {
    min-height: 38px;
    padding: 8px 13px;
    margin: 0;
    border: 1px solid transparent;
    border-radius: 11px;
    background: rgba(255,255,255,.025);
    transition: background .2s ease, border-color .2s ease, transform .2s ease;
}

div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) div[role="radiogroup"] label:hover {
    background: rgba(233,180,76,.09);
    border-color: rgba(233,180,76,.22);
    transform: translateY(-1px);
}

div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) div[role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(135deg, rgba(233,180,76,.2), rgba(233,180,76,.09));
    border-color: rgba(233,180,76,.52);
    box-shadow: inset 0 0 0 1px rgba(233,180,76,.06), 0 5px 16px rgba(0,0,0,.16);
}

div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) div[role="radiogroup"] label p {
    color: #b9c2d0;
    font-size: 12px;
    font-weight: 700;
    white-space: nowrap;
}

div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) div[role="radiogroup"] label:has(input:checked) p {
    color: var(--gold-light);
}

div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) div[role="radiogroup"] label > div:first-child {
    display: none;
}

@media (max-width: 900px) {
    div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) {
        align-items: flex-start;
        flex-direction: column;
        gap: 13px;
        padding: 15px;
    }

    div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) div[role="radiogroup"] {
        justify-content: flex-start;
    }
}

@media (max-width: 520px) {
    div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) div[role="radiogroup"] {
        gap: 5px;
    }

    div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) div[role="radiogroup"] label {
        padding: 7px 9px;
    }

    div[data-testid="stHorizontalBlock"]:has(.top-navigation-brand) div[role="radiogroup"] label p {
        font-size: 11px;
    }
}

/* ============================================================
   HOME HERO
   ============================================================ */

.hero {
    position: relative;
    overflow: hidden;
    border-radius: 26px;
    padding: 48px 44px;
    margin-bottom: 28px;
    background:
        radial-gradient(circle at 85% 20%, rgba(233,180,76,.18), transparent 30%),
        linear-gradient(120deg, #171e2c, #0e1420 75%);
    border: 1px solid rgba(233,180,76,.28);
    box-shadow: 0 20px 70px rgba(0,0,0,.25);
}

.hero:after {
    content: "C";
    position: absolute;
    right: 7%;
    top: -75px;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 330px;
    font-weight: 800;
    color: rgba(233,180,76,.045);
    pointer-events: none;
}

.hero-tag, .section-label {
    color: var(--gold);
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 3px;
    margin-bottom: 12px;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(36px, 5vw, 64px);
    line-height: 1.08;
    font-weight: 800;
    color: white;
    position: relative;
    z-index: 1;
}

.hero-title span {
    color: var(--gold);
}

.hero-desc {
    max-width: 600px;
    color: #b4bdcd;
    font-size: 15px;
    line-height: 1.8;
    margin-top: 17px;
    position: relative;
    z-index: 1;
}

/* ============================================================
   GENERAL COMPONENTS
   ============================================================ */

.section-heading {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 29px;
    font-weight: 700;
    color: white;
    margin-bottom: 4px;
}

.section-subtitle {
    color: var(--muted);
    font-size: 13px;
    line-height: 1.7;
    margin-bottom: 20px;
}

.movie-card {
    background: linear-gradient(145deg, #1a2231, #111722);
    border: 1px solid rgba(255,255,255,.075);
    border-radius: 17px;
    padding: 19px;
    min-height: 170px;
    margin-bottom: 8px;
    transition: all .25s ease;
    box-shadow: 0 8px 25px rgba(0,0,0,.13);
}

.movie-card:hover {
    border-color: rgba(233,180,76,.55);
    transform: translateY(-4px);
    box-shadow: 0 14px 35px rgba(0,0,0,.25);
}

.movie-icon {
    font-size: 29px;
    margin-bottom: 12px;
}

.movie-title {
    color: white;
    font-size: 16px;
    line-height: 1.4;
    font-weight: 700;
    margin-bottom: 12px;
    overflow-wrap: anywhere;
}

.movie-genre {
    display: inline-block;
    background: rgba(233,180,76,.12);
    border: 1px solid rgba(233,180,76,.2);
    color: var(--gold-light);
    padding: 5px 10px;
    border-radius: 30px;
    font-size: 10px;
    font-weight: 700;
}

.movie-year {
    display: block;
    color: #9ca8bb;
    font-size: 11px;
    margin-top: 12px;
}

.feature-panel {
    background: linear-gradient(130deg, #192232, #111722);
    border: 1px solid rgba(233,180,76,.18);
    border-radius: 19px;
    padding: 23px;
    margin-bottom: 17px;
}

.feature-title {
    color: var(--gold);
    font-size: 20px;
    font-weight: 800;
    margin-bottom: 8px;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #171f2e, #111722);
    border: 1px solid rgba(255,255,255,.075);
    padding: 17px;
    border-radius: 15px;
}

div[data-testid="stMetricValue"] {
    color: var(--gold);
    font-family: 'Space Grotesk', sans-serif;
}

div[data-testid="stMetricLabel"] {
    color: #aab4c5;
}

.stButton > button {
    background: linear-gradient(110deg, #e9b44c, #d69b32);
    color: #151515;
    border: none;
    border-radius: 10px;
    font-weight: 800;
    transition: all .2s ease;
}

.stButton > button:hover {
    background: #ffd477;
    color: #111;
    border: none;
    transform: translateY(-2px);
}

.stDownloadButton > button {
    background: #202a3a;
    color: white;
    border: 1px solid rgba(233,180,76,.3);
    border-radius: 10px;
}

.stTextInput input,
.stSelectbox div[data-baseweb="select"],
.stNumberInput input {
    background-color: #151d2a;
    border-radius: 10px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 12px;
}

hr {
    border-color: rgba(255,255,255,.09);
}

.footer {
    text-align: center;
    color: #707c90;
    font-size: 11px;
    line-height: 2;
    padding: 35px 0 5px;
    letter-spacing: .5px;
}

.small-note {
    color: #8995a8;
    font-size: 11px;
}

/* ============================================================
   PREMIUM GENRE EXPLORER
   ============================================================ */

.genre-explorer {
    padding: 22px 23px 18px;
    margin: 17px 0 21px;
    border: 1px solid rgba(233,180,76,.23);
    border-radius: 20px;
    background:
        radial-gradient(circle at 95% 0%, rgba(233,180,76,.08), transparent 30%),
        linear-gradient(145deg, rgba(25,34,49,.96), rgba(15,22,34,.98));
    box-shadow: 0 14px 38px rgba(0,0,0,.17);
}

.genre-explorer-kicker {
    color: #e9b44c;
    font-size: 9px;
    font-weight: 800;
    letter-spacing: 2.5px;
    margin-bottom: 8px;
}

.genre-explorer-title {
    color: #fff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 22px;
    font-weight: 700;
    margin-bottom: 5px;
}

.genre-explorer-copy {
    color: #929caf;
    font-size: 12px;
    line-height: 1.7;
}

.genre-selection-status {
    display: inline-block;
    margin: 14px 0 5px;
    padding: 7px 12px;
    border: 1px solid rgba(233,180,76,.28);
    border-radius: 30px;
    background: rgba(233,180,76,.08);
    color: #ffd477;
    font-size: 11px;
    font-weight: 700;
}

.st-key-genre-tile-active .stButton > button {
    min-height: 82px;
    width: 100%;
    white-space: pre-wrap;
    border: 1px solid rgba(255,212,119,.75);
    border-radius: 15px;
    background:
        linear-gradient(135deg, rgba(233,180,76,.27), rgba(214,155,50,.13));
    color: #ffe1a0;
    box-shadow:
        0 7px 20px rgba(233,180,76,.09),
        inset 0 0 0 1px rgba(233,180,76,.08);
    font-size: 13px;
    line-height: 1.5;
    font-weight: 800;
}

.st-key-genre-tile-idle .stButton > button {
    min-height: 82px;
    width: 100%;
    white-space: pre-wrap;
    border: 1px solid rgba(255,255,255,.085);
    border-radius: 15px;
    background:
        linear-gradient(145deg, #1a2433, #111925);
    color: #e3e8f0;
    box-shadow: inset 0 1px 0 rgba(255,255,255,.035);
    font-size: 13px;
    line-height: 1.5;
    font-weight: 700;
}

.st-key-genre-tile-idle .stButton > button:hover {
    border-color: rgba(233,180,76,.55);
    background:
        linear-gradient(145deg, rgba(233,180,76,.15), #172130);
    color: #ffd477;
}

.genre-tile-caption {
    color: #8794a8;
    font-size: 10px;
    text-align: center;
    margin-top: -7px;
    margin-bottom: 8px;
}

.genre-explorer-divider {
    height: 1px;
    margin: 17px 0;
    background: linear-gradient(90deg, transparent, rgba(233,180,76,.22), transparent);
}

@media (max-width: 700px) {
    .hero {
        padding: 30px 23px;
    }

    .hero:after {
        font-size: 170px;
        top: 0;
        right: -15px;
    }

    .hero-title {
        font-size: 38px;
    }

    .section-heading {
        font-size: 24px;
    }

    .genre-explorer {
        padding: 17px 13px;
    }

    .genre-explorer-title {
        font-size: 19px;
    }

    .st-key-genre-tile-active .stButton > button,
    .st-key-genre-tile-idle .stButton > button {
        min-height: 72px;
        font-size: 11px;
        padding: 7px 4px;
    }
}

/* ============================================================
   CINEMATIC AI RECOMMENDATION STUDIO
   ============================================================ */

.ai-hero {
    position: relative;
    overflow: hidden;
    min-height: 245px;
    padding: 34px 38px;
    margin: 8px 0 22px;
    border-radius: 25px;
    border: 1px solid rgba(233,180,76,.34);
    background:
        radial-gradient(circle at 82% 35%, rgba(233,180,76,.22), transparent 23%),
        radial-gradient(circle at 68% 90%, rgba(91,112,190,.20), transparent 34%),
        linear-gradient(118deg, #1b2434 0%, #101725 54%, #0b111d 100%);
    box-shadow: 0 22px 65px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.05);
}

.ai-hero:after {
    content: "AI";
    position: absolute;
    right: 5%;
    top: -40px;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 190px;
    line-height: 1;
    font-weight: 800;
    letter-spacing: -16px;
    color: rgba(255,212,119,.055);
    pointer-events: none;
}

.ai-hero-kicker {
    color: #ffd477;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 3px;
    margin-bottom: 15px;
}

.ai-hero-title {
    position: relative;
    z-index: 1;
    max-width: 720px;
    color: #fff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(31px, 4vw, 48px);
    line-height: 1.12;
    font-weight: 800;
    letter-spacing: -1.5px;
}

.ai-hero-title span {
    color: #f0bd58;
}

.ai-hero-copy {
    position: relative;
    z-index: 1;
    max-width: 650px;
    margin-top: 13px;
    color: #b4bfd0;
    font-size: 13px;
    line-height: 1.8;
}

.ai-hero-tags {
    position: relative;
    z-index: 1;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 22px;
}

.ai-hero-tag {
    padding: 7px 11px;
    border: 1px solid rgba(233,180,76,.22);
    border-radius: 30px;
    background: rgba(255,255,255,.045);
    color: #e4e9f1;
    font-size: 10px;
    font-weight: 700;
}

.ai-search-panel {
    padding: 23px 25px 19px;
    margin: 0 0 20px;
    border: 1px solid rgba(233,180,76,.25);
    border-radius: 20px;
    background: linear-gradient(145deg, rgba(25,34,49,.96), rgba(15,22,34,.98));
    box-shadow: 0 14px 38px rgba(0,0,0,.19);
}

.ai-search-heading {
    color: #fff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 21px;
    font-weight: 700;
    margin-bottom: 5px;
}

.ai-search-copy {
    color: #9da9bc;
    font-size: 12px;
    margin-bottom: 14px;
}

.ai-selected-panel {
    padding: 16px 19px;
    margin: 12px 0 18px;
    border: 1px solid rgba(76,195,145,.34);
    border-radius: 16px;
    background: linear-gradient(110deg, rgba(24,77,63,.28), rgba(20,30,43,.92));
}

.ai-selected-label {
    color: #7ce0b4;
    font-size: 9px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 6px;
}

.ai-selected-title {
    color: white;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 19px;
    font-weight: 700;
}

.ai-control-panel {
    padding: 20px 23px;
    margin: 18px 0;
    border: 1px solid rgba(233,180,76,.20);
    border-radius: 18px;
    background: linear-gradient(145deg, rgba(25,34,49,.92), rgba(15,22,34,.96));
}

.ai-results-heading {
    color: #fff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 25px;
    font-weight: 800;
    margin: 8px 0 5px;
}

.ai-results-heading span {
    color: #ffd477;
}

.ai-results-subtitle {
    color: #929caf;
    font-size: 12px;
    margin-bottom: 18px;
}

@media (max-width: 700px) {
    .ai-hero {
        padding: 27px 23px;
        min-height: 220px;
    }

    .ai-hero:after {
        right: 2%;
        top: 5px;
        font-size: 115px;
    }

    .ai-hero-title {
        font-size: 34px;
    }

    .ai-search-panel {
        padding: 19px 17px;
    }
}

</style>
""", unsafe_allow_html=True)
    padding: 17px 19px 7px;
    margin: 14px 0 18px;
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 16px;
    background: rgba(17,23,36,.76);
}

.ai-results-heading {
    display: flex;
    align-items: center;
    gap: 10px;
    color: #fff;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 25px;
    font-weight: 700;
    margin: 8px 0 3px;
}

.ai-results-heading span {
    color: #f0bd58;
}

.ai-results-subtitle {
    color: #96a2b5;
    font-size: 12px;
    margin-bottom: 17px;
}

.ai-search-panel + div[data-testid="stTextInput"] label {
    color: #d9e0eb;
    font-weight: 700;
}

div[data-testid="stButton"] button[kind="secondary"] {
    min-height: 44px;
}

@media (max-width: 700px) {
    .ai-hero {
        padding: 27px 23px;
        min-height: 220px;
    }

    .ai-hero:after {
        right: 2%;
        top: 5px;
        font-size: 115px;
    }

    .ai-hero-title {
        font-size: 34px;
    }

    .ai-search-panel {
        padding: 19px 17px;
    }
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# LOAD RECOMMENDATION ENGINE
# ============================================================

@st.cache_resource
def load_recommender():
    dataset_path = Path(__file__).resolve().parent / "movies.csv"
    return MovieRecommender(str(dataset_path))


try:
    recommender = load_recommender()
    movies = recommender.movies[["title", "genre"]].copy()

except Exception as error:
    st.error("Unable to load the movie recommendation engine.")
    st.exception(error)
    st.stop()


if movies.empty:
    st.error("The movie dataset is empty.")
    st.stop()


# ============================================================
# DATA PREPARATION
# ============================================================

def extract_year(title):
    match = re.search(r"\((18|19|20)\d{2}\)\s*$", str(title))

    if match:
        return int(match.group(0).strip("() "))

    return None


movies["title"] = movies["title"].astype(str)
movies["genre"] = movies["genre"].fillna("Unknown").astype(str)
movies["year"] = movies["title"].apply(extract_year)

movies = movies.drop_duplicates(subset=["title"]).reset_index(drop=True)

available_years = sorted(
    movies["year"].dropna().astype(int).unique().tolist()
)

available_genres = recommender.get_genres()


# ============================================================
# SESSION STATE
# ============================================================

defaults = {
    "watchlist": [],
    "selected_movie": None,
    "random_movie": None,
    "discover_page": 1,
    "Navigation": "🏠 Home",
    "tmdb_details_movie": None,
    "ai_recommendations_requested": False,
    "discover_genre": "All Genres"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Migrate older single-genre sessions without overwriting
# a previously selected multi-genre list.
if (
    "discover_genres" not in st.session_state
    or not isinstance(st.session_state["discover_genres"], list)
):
    old_genre = st.session_state.get("discover_genre", "All Genres")

    st.session_state["discover_genres"] = (
        [] if old_genre == "All Genres" else [old_genre]
    )

# Process Home quick-navigation requests BEFORE creating
# the navigation radio widget.

if st.session_state.get("home_navigation"):
    destination = st.session_state.pop("home_navigation")

    destinations = {
        "discover": "🔎 Discover",
        "ai": "🤖 AI Recommendations",
        "watchlist": "❤️ Watchlist"
    }

    if destination in destinations:
        st.session_state["Navigation"] = destinations[destination]


# ============================================================
# DISCOVER FILTER FUNCTIONS
# ============================================================

def reset_discover_filters():
    st.session_state["discover_search_query"] = ""
    st.session_state["discover_genres"] = []
    st.session_state["discover_genre"] = "All Genres"
    st.session_state["discover_year_mode"] = "All Years"
    st.session_state["discover_sort"] = "Title A–Z"
    st.session_state["discover_results_page"] = 1

    if available_years:
        st.session_state["discover_selected_year"] = max(available_years)
        st.session_state["discover_year_range"] = (
            min(available_years),
            max(available_years)
        )


def select_discover_genre(genre):
    """
    Toggle genre selection.

    Selecting All Genres clears every selected genre.
    Selecting a genre adds it.
    Clicking an already selected genre removes it.
    """

    selected = list(
        st.session_state.get("discover_genres", [])
    )

    if genre == "All Genres":
        selected = []

    elif genre in selected:
        selected.remove(genre)

    else:
        selected.append(genre)

    st.session_state["discover_genres"] = selected

    # Backward-compatible state value.
    st.session_state["discover_genre"] = (
        selected[0] if len(selected) == 1 else "All Genres"
    )

    st.session_state["discover_results_page"] = 1


def apply_genre_filter(data, selected_genres):
    """
    OR filtering:
    Return movies matching ANY selected genre.
    """

    if isinstance(selected_genres, str):
        selected_genres = (
            [] if selected_genres == "All Genres"
            else [selected_genres]
        )

    selected_genres = {
        str(genre).strip()
        for genre in (selected_genres or [])
        if str(genre).strip()
    }

    if not selected_genres:
        return data

    def matches_selected_genre(value):
        movie_genres = {
            item.strip()
            for item in str(value).split(",")
            if item.strip()
        }

        return bool(movie_genres.intersection(selected_genres))

    return data[
        data["genre"].fillna("").apply(matches_selected_genre)
    ]


def get_genre_count(genre):
    """Count unique movie titles belonging to a genre."""

    if genre == "All Genres":
        return len(movies)

    matching = movies["genre"].fillna("").apply(
        lambda value: genre in [
            item.strip()
            for item in str(value).split(",")
        ]
    )

    return int(matching.sum())


def get_genre_icon(genre):

    icons = {
        "Action": "💥",
        "Adventure": "🧭",
        "Animation": "✨",
        "Children": "🧸",
        "Comedy": "😂",
        "Crime": "🕵️",
        "Documentary": "🎥",
        "Drama": "🎭",
        "Fantasy": "🪄",
        "Film-Noir": "🌑",
        "Horror": "👻",
        "IMAX": "🎞️",
        "Musical": "🎵",
        "Mystery": "🔍",
        "Romance": "❤️",
        "Sci-Fi": "🚀",
        "Thriller": "⚡",
        "War": "🛡️",
        "Western": "🤠",
        "Unknown": "🎬"
    }

    return icons.get(str(genre), "🎬")


def get_genre_key(genre):
    """Create a safe, stable key for genre tile containers."""

    safe = re.sub(
        r"[^a-zA-Z0-9_-]",
        "-",
        str(genre).lower()
    )

    return safe.strip("-") or "genre"


# ============================================================
# PREMIUM MULTI-GENRE EXPLORER
# ============================================================

def render_genre_explorer():
    """Display interactive multi-select genre tiles."""

    selected_genres = list(
        st.session_state.get("discover_genres", [])
    )

    st.markdown("""
    <div class="genre-explorer">
        <div class="genre-explorer-kicker">
            EXPLORE BY CATEGORY
        </div>

        <div class="genre-explorer-title">
            What are you in the mood for?
        </div>

        <div class="genre-explorer-copy">
            Select multiple genres to combine your interests.
            Results include movies matching at least one selected genre.
        </div>
    </div>
    """, unsafe_allow_html=True)

    all_columns = st.columns(4)

    with all_columns[0]:

        all_active = len(selected_genres) == 0

        all_container_key = (
            "genre-tile-active-all"
            if all_active
            else "genre-tile-idle-all"
        )

        with st.container(
            key=all_container_key,
            border=True
        ):

            st.button(
                f"{'✓ ' if all_active else ''}🎬 All Movies\n"
                f"{len(movies):,} titles",
                key="discover_genre_all",
                type="primary" if all_active else "secondary",
                use_container_width=True,
                on_click=select_discover_genre,
                args=("All Genres",)
            )

    genres = sorted(
        [str(genre) for genre in available_genres],
        key=lambda value: value.lower()
    )

    genre_columns = st.columns(4)

    for index, genre in enumerate(genres):

        column = genre_columns[index % 4]

        icon = get_genre_icon(genre)
        count = get_genre_count(genre)

        is_active = genre in selected_genres

        safe_key = get_genre_key(genre)

        container_key = (
            f"genre-tile-active-{safe_key}"
            if is_active
            else f"genre-tile-idle-{safe_key}"
        )

        with column:

            with st.container(
                key=container_key,
                border=True
            ):

                selection_icon = "✓ " if is_active else ""

                st.button(
                    f"{selection_icon}{icon}  {genre}\n"
                    f"{count:,} movies",
                    key=f"discover_genre_{safe_key}",
                    type="primary" if is_active else "secondary",
                    use_container_width=True,
                    on_click=select_discover_genre,
                    args=(genre,)
                )

    if not selected_genres:
        status_text = f"✓ Showing all {len(movies):,} movies"
    else:
        selected_names = ", ".join(selected_genres)
        status_text = (
            f"✓ {len(selected_genres)} genres selected: "
            f"{selected_names}"
        )

    st.markdown(
        f"""
        <div class="genre-selection-status">
            {html.escape(status_text)}
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# SHARED UI HELPERS
# ============================================================

def section_heading(kicker, heading, subtitle=""):
    """Render a consistent premium section heading."""

    st.markdown(
        f"""
        <div style="margin: 8px 0 22px;">
            <div class="section-label">
                {html.escape(str(kicker))}
            </div>
            <div class="section-heading">
                {html.escape(str(heading))}
            </div>
            <div class="section-subtitle">
                {html.escape(str(subtitle))}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def select_ai_movie(title):
    """Save the selected movie as the AI recommendation starting point."""

    st.session_state["selected_movie"] = str(title)
    st.session_state["ai_recommendations_requested"] = False


def clear_ai_movie_selection():
    """Clear the current AI recommendation starting movie."""

    st.session_state["selected_movie"] = None
    st.session_state["ai_recommendations_requested"] = False


def movie_card(movie, key_prefix):
    """Render one movie card with poster, details and watchlist action."""

    title = str(movie.get("title", "Untitled"))
    year = movie.get("year", extract_year(title))
    genre = str(movie.get("genre", "Unknown") or "Unknown")
    saved = title in st.session_state.get("watchlist", [])

    with st.container(border=True):

        render_movie_poster(title)

        st.markdown(
            f"""
            <div style="min-height:58px;text-align:center;">
                <div style="font-size:15px;font-weight:750;color:#f5f6fa;">
                    {html.escape(title)}
                </div>
                <div style="font-size:11px;color:#aab3c2;margin-top:5px;">
                    {html.escape(str(year or "Year unknown"))}
                    &nbsp;·&nbsp; {html.escape(genre)}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "✓ Saved to Watchlist" if saved else "＋ Add to Watchlist",
            key=f"{key_prefix}_watchlist",
            use_container_width=True,
            type="primary" if saved else "secondary"
        ):

            if saved:
                st.session_state["watchlist"] = [
                    item
                    for item in st.session_state["watchlist"]
                    if item != title
                ]
            else:
                st.session_state["watchlist"].append(title)

            st.rerun()

        if st.button(
            "View Movie Details",
            key=f"{key_prefix}_details",
            use_container_width=True
        ):
            render_movie_details_dialog(title)


def render_movie_grid(data, key_prefix):
    """Render movie cards in a three-column grid."""

    if data is None or data.empty:
        st.info("No movies are available to display.")
        return

    columns_per_row = 3

    for row_start in range(0, len(data), columns_per_row):

        row = data.iloc[
            row_start:row_start + columns_per_row
        ]

        columns = st.columns(columns_per_row, gap="medium")

        for offset, (_, movie) in enumerate(row.iterrows()):

            with columns[offset]:
                movie_card(
                    movie,
                    f"{key_prefix}_{row_start + offset}"
                )


def render_recommendation_ott(title, region="IN"):
    """Show streaming and rental providers for a recommended movie."""

    try:
        providers = get_movie_watch_providers(title, region)
    except Exception:
        providers = {}

    provider_groups = [
        ("flatrate", "Stream"),
        ("free", "Free"),
        ("ads", "With ads"),
        ("rent", "Rent"),
        ("buy", "Buy")
    ]

    available = []

    for key, label in provider_groups:

        entries = (
            providers.get(key, [])
            if isinstance(providers, dict)
            else []
        )

        names = []

        for provider in entries:
            if (
                isinstance(provider, dict)
                and provider.get("provider_name")
            ):
                names.append(str(provider["provider_name"]))

        if names:
            available.append((label, names))

    if not available:
        st.caption(
            "Streaming availability is not listed for this region."
        )
        return

    st.markdown("**Where to watch**")

    for label, names in available:
        st.caption(f"{label}: " + " · ".join(names))

    watch_link = (
        providers.get("link")
        if isinstance(providers, dict)
        else None
    )

    if watch_link:
        st.markdown(
            f"[View streaming options]({watch_link})"
        )


# ============================================================
# TOP NAVIGATION
# ============================================================

nav_left, nav_right = st.columns([1.05, 3.4])

with nav_left:

    st.markdown("""
    <div class="top-navigation-brand">🎬 CINE<span>MATCH</span>
        <div class="top-navigation-caption">THE MOVIE DISCOVERY EXPERIENCE</div>
    </div>
    """, unsafe_allow_html=True)

with nav_right:

    page = st.radio(
        "Navigation",
        [
            "🏠 Home",
            "🔎 Discover",
            "🤖 AI Recommendations",
            "❤️ Watchlist",
            "📊 Analytics"
        ],
        key="Navigation",
        horizontal=True,
        label_visibility="collapsed"
    )

st.markdown(
    f'<div style="color:#8995a8;font-size:10px;text-align:right;'
    f'margin-top:-18px;margin-bottom:18px;">'
    f'❤️ {len(st.session_state.watchlist)} SAVED MOVIES</div>',
    unsafe_allow_html=True
)


# ============================================================
# HOME
# ============================================================

if page == "🏠 Home":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">WELCOME TO YOUR MOVIE UNIVERSE</div>
        <div class="hero-title">
            Every Movie.<br>
            A New <span>Adventure.</span>
        </div>
        <div class="hero-desc">
            Discover thousands of movies, explore genres and release years,
            get intelligent recommendations, and create your personal
            movie watchlist.
        </div>
    </div>
    """, unsafe_allow_html=True)

    stats = recommender.get_statistics()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Movies in Collection", f"{stats['total_movies']:,}")
    c2.metric("Available Genres", stats["total_genres"])
    c3.metric("Saved Movies", len(st.session_state.watchlist))
    c4.metric("Release Years", f"{len(available_years):,}")

    st.write("")

    section_heading(
        "DISCOVER SOMETHING NEW",
        "Explore CineMatch",
        "Choose how you want to discover your next movie."
    )

    q1, q2, q3 = st.columns(3)

    with q1:

        st.markdown("""
        <div class="feature-panel">
            <div style="font-size:29px;">🔎</div>
            <div class="feature-title">Explore Movies</div>
            <div class="small-note">
                Search thousands of titles with genre and year filters.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Explore Collection",
            key="home_discover",
            use_container_width=True
        ):
            st.session_state.home_navigation = "discover"
            st.rerun()

    with q2:

        st.markdown("""
        <div class="feature-panel">
            <div style="font-size:29px;">🤖</div>
            <div class="feature-title">AI Suggestions</div>
            <div class="small-note">
                Find similar movies using the recommendation engine.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Find Recommendations",
            key="home_ai",
            use_container_width=True
        ):
            st.session_state.home_navigation = "ai"
            st.rerun()

    with q3:

        st.markdown("""
        <div class="feature-panel">
            <div style="font-size:29px;">❤️</div>
            <div class="feature-title">Your Watchlist</div>
            <div class="small-note">
                Keep track of movies you want to watch.
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Open Watchlist",
            key="home_watch",
            use_container_width=True
        ):
            st.session_state.home_navigation = "watchlist"
            st.rerun()

    st.divider()

    section_heading(
        "TONIGHT'S PICK",
        "Let CineMatch Surprise You",
        "Not sure what to watch? Discover a random movie from the collection."
    )

    if st.button(
        "🎲 Pick a Random Movie",
        use_container_width=True
    ):

        random_index = random.randrange(len(movies))
        st.session_state.random_movie = movies.iloc[random_index]["title"]

    if st.session_state.random_movie:

        random_result = movies[
            movies["title"] == st.session_state.random_movie
        ]

        if not random_result.empty:

            st.markdown(
                f"""
                <div class="feature-panel">
                    <div class="section-label">YOUR RANDOM DISCOVERY</div>
                    <div style="font-size:25px;font-weight:800;color:white;">
                        {html.escape(st.session_state.random_movie)}
                    </div>
                    <div class="small-note">
                        A new story is waiting to be discovered.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            movie_card(random_result.iloc[0], "random_pick")

    st.divider()

    section_heading(
        "START WATCHING",
        "Popular Picks From Your Collection",
        "A selection of movies from your dataset."
    )

    render_movie_grid(movies.head(9).copy(), "home_featured")

    st.markdown("""
    <div class="feature-panel">
        <div class="feature-title">✨ Powered by Machine Learning</div>
        <div class="small-note">
            CineMatch uses TF-IDF feature extraction and cosine similarity
            to identify movies with similar content characteristics.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# DISCOVER
# ============================================================

elif page == "🔎 Discover":

    section_heading(
        "THE MOVIE LIBRARY",
        "Find Your Next Favorite",
        "Search, filter, sort, and explore your movie collection."
    )

    query = st.text_input(
        "Search by movie title or keyword",
        placeholder="Try Toy Story, Matrix, Comedy...",
        key="discover_search_query"
    )

    render_genre_explorer()

    selected_genres = st.session_state.get(
        "discover_genres",
        []
    )

    st.markdown("#### Refine Your Search")

    f1, f2 = st.columns(2)

    with f1:

        year_mode = st.selectbox(
            "Release Year",
            [
                "All Years",
                "Choose a Year",
                "Choose a Year Range",
                "Unknown Year"
            ],
            key="discover_year_mode"
        )

    with f2:

        sort_mode = st.selectbox(
            "Sort Results",
            [
                "Title A–Z",
                "Title Z–A",
                "Newest First",
                "Oldest First"
            ],
            key="discover_sort"
        )

    selected_year = None
    year_range = None

    if year_mode == "Choose a Year" and available_years:

        selected_year = st.selectbox(
            "Select a release year",
            sorted(available_years, reverse=True),
            key="discover_selected_year"
        )

    elif year_mode == "Choose a Year Range" and available_years:

        year_range = st.slider(
            "Select a release period",
            min_value=min(available_years),
            max_value=max(available_years),
            value=(
                min(available_years),
                max(available_years)
            ),
            key="discover_year_range"
        )

    if st.button(
        "↺ Reset All Filters",
        key="discover_reset_filters",
        use_container_width=False
    ):
        reset_discover_filters()
        st.rerun()

    filtered = movies.copy()

    if query.strip():

        query_lower = query.strip().lower()

        filtered = filtered[
            filtered["title"].str.lower().str.contains(
                query_lower,
                regex=False,
                na=False
            )
            |
            filtered["genre"].str.lower().str.contains(
                query_lower,
                regex=False,
                na=False
            )
        ]

    filtered = apply_genre_filter(
        filtered,
        selected_genres
    )

    if year_mode == "Choose a Year" and selected_year is not None:

        filtered = filtered[
            filtered["year"] == selected_year
        ]

    elif year_mode == "Choose a Year Range" and year_range:

        filtered = filtered[
            filtered["year"].between(
                year_range[0],
                year_range[1]
            )
        ]

    elif year_mode == "Unknown Year":

        filtered = filtered[
            filtered["year"].isna()
        ]

    if sort_mode == "Title A–Z":
        filtered = filtered.sort_values("title")

    elif sort_mode == "Title Z–A":
        filtered = filtered.sort_values(
            "title",
            ascending=False
        )

    elif sort_mode == "Newest First":
        filtered = filtered.sort_values(
            "year",
            ascending=False,
            na_position="last"
        )

    elif sort_mode == "Oldest First":
        filtered = filtered.sort_values(
            "year",
            ascending=True,
            na_position="last"
        )

    st.divider()

    st.markdown(
        f"""
        <div class="feature-panel">
            <div class="section-label">YOUR DISCOVERY RESULTS</div>
            <div style="font-size:28px;font-weight:800;color:white;">
                {len(filtered):,} Movies Found
            </div>
            <div class="small-note">
                Your results update automatically when you change filters.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if filtered.empty:
        st.warning(
            "No movies match your current filters. "
            "Try selecting different genres or resetting the filters."
        )

    else:

        page_size = 12

        total_pages = max(
            1,
            math.ceil(len(filtered) / page_size)
        )

        current_page = min(
            max(
                1,
                st.session_state.get("discover_results_page", 1)
            ),
            total_pages
        )

        st.session_state["discover_results_page"] = current_page

        start_index = (current_page - 1) * page_size
        end_index = start_index + page_size

        visible_movies = filtered.iloc[
            start_index:end_index
        ]

        st.caption(
            f"Showing {start_index + 1}–"
            f"{min(end_index, len(filtered))} "
            f"of {len(filtered):,} movies"
        )

        render_movie_grid(
            visible_movies,
            f"discover_page_{current_page}"
        )

        if total_pages > 1:

            st.divider()

            previous_col, page_col, next_col = st.columns(
                [1, 2, 1]
            )

            with previous_col:

                if st.button(
                    "← Previous",
                    disabled=current_page <= 1,
                    use_container_width=True
                ):
                    st.session_state["discover_results_page"] -= 1
                    st.rerun()

            with page_col:

                st.markdown(
                    f"""
                    <div style="text-align:center;padding:10px;color:#aab4c5;">
                        Page <b style="color:#ffd477;">{current_page}</b>
                        of {total_pages}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with next_col:

                if st.button(
                    "Next →",
                    disabled=current_page >= total_pages,
                    use_container_width=True
                ):
                    st.session_state["discover_results_page"] += 1
                    st.rerun()

# ============================================================
# AI RECOMMENDATIONS
# ============================================================

elif page == "🤖 AI Recommendations":

    st.markdown("""
    <div class="ai-hero">
        <div class="ai-hero-kicker">CINEMATIC INTELLIGENCE · YOUR NEXT WATCH STARTS HERE</div>
        <div class="ai-hero-title">Find your next <span>favourite story.</span></div>
        <div class="ai-hero-copy">
            Tell CineMatch what you loved. Our content-based recommendation engine
            explores movie similarities and brings your next watch-worthy discoveries
            into one place.
        </div>
        <div class="ai-hero-tags">
            <span class="ai-hero-tag">✦ AI-powered discovery</span>
            <span class="ai-hero-tag">◉ Similarity matching</span>
            <span class="ai-hero-tag">▣ Streaming availability</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="ai-search-panel">
        <div class="section-label">01 / CHOOSE YOUR INSPIRATION</div>
        <div class="ai-search-heading">Which movie should we start with?</div>
        <div class="ai-search-copy">
            Search the collection and select a title. We’ll build a collection of
            similar movies around your choice.
        </div>
    </div>
    """, unsafe_allow_html=True)

    search_query_ai = st.text_input(
        "Search movies",
        placeholder="🔎  Type a movie title — e.g. Interstellar, The Dark Knight...",
        key="ai_movie_search_query"
    )

    if search_query_ai.strip():

        search_matches = movies[
            movies["title"].str.contains(
                re.escape(search_query_ai.strip()),
                case=False,
                na=False
            )
        ].head(8)

        if search_matches.empty:

            st.info("No matching movie found. Try another title.")

        else:

            st.caption(
                f"{len(search_matches)} matching title(s) — choose one:"
            )

            result_cols = st.columns(2)

            for result_index, (_, result_movie) in enumerate(
                search_matches.iterrows()
            ):

                with result_cols[result_index % 2]:

                    result_title = str(result_movie["title"])
                    result_year = extract_year(result_title)

                    result_label = (
                        f"🎬 {result_title} · {result_year or 'Year unknown'}"
                    )

                    st.button(
                        result_label,
                        key=f"ai_search_result_{result_index}",
                        use_container_width=True,
                        on_click=select_ai_movie,
                        args=(result_title,)
                    )

    chosen_existing = st.session_state.get("selected_movie")

    if chosen_existing:

        st.markdown(
            f'<div class="ai-selected-panel">'
            f'<div class="ai-selected-label">✓ YOUR STARTING MOVIE IS SELECTED</div>'
            f'<div class="ai-selected-title">🎞️ {html.escape(chosen_existing)}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        st.button(
            "✕ Change selected movie",
            key="change_ai_selected_movie",
            on_click=clear_ai_movie_selection
        )

    # --------------------------------------------------------
    # RECOMMENDATION YEAR FILTERS
    # --------------------------------------------------------

    st.markdown("""
    <div class="ai-control-panel">
        <div class="section-label">02 / PERSONALISE YOUR DISCOVERIES</div>
        <div style="font-family:'Space Grotesk',sans-serif;font-size:18px;
                    font-weight:700;color:#f5f6fa;margin-bottom:5px;">
            Fine-tune your movie night
        </div>
        <div class="small-note">
            Set a release period and choose the country for streaming availability.
        </div>
    </div>
    """, unsafe_allow_html=True)

    year_mode_ai = st.selectbox(
        "Release Year",
        [
            "All Years",
            "Choose a Year",
            "Choose a Year Range",
            "Unknown Year"
        ],
        key="ai_year_mode"
    )

    selected_year_ai = None
    year_range_ai = None

    if year_mode_ai == "Choose a Year" and available_years:

        selected_year_ai = st.selectbox(
            "Select a release year",
            sorted(available_years, reverse=True),
            key="ai_selected_year"
        )

    elif year_mode_ai == "Choose a Year Range" and available_years:

        year_range_ai = st.slider(
            "Select a release period",
            min_value=min(available_years),
            max_value=max(available_years),
            value=(min(available_years), max(available_years)),
            key="ai_year_range"
        )

    st.caption(
        "The year filter applies to recommended movies, "
        "not to the movie you select above."
    )

    # --------------------------------------------------------
    # OTT COUNTRY
    # --------------------------------------------------------

    ott_regions = {
        "India": "IN",
        "United States": "US",
        "United Kingdom": "GB",
        "Canada": "CA",
        "Australia": "AU",
    }

    ott_country = st.selectbox(
        "🌍 Show OTT availability in",
        list(ott_regions.keys()),
        index=0,
        key="ai_ott_country"
    )

    ott_region = ott_regions[ott_country]

    # --------------------------------------------------------
    # GENERATE RECOMMENDATIONS
    # --------------------------------------------------------

    if st.button(
        "✨ Discover Similar Movies",
        use_container_width=True,
        key="generate_ai_recommendations"
    ):

        if not st.session_state.get("selected_movie"):

            st.warning("Search for a movie and select one first.")

        else:

            st.session_state["ai_recommendations_requested"] = True

    chosen = (
        st.session_state.selected_movie
        if st.session_state.get("ai_recommendations_requested")
        else None
    )

    if chosen:

        st.divider()

        st.markdown(
            f"""
            <div class="section-label">YOUR SELECTED MOVIE</div>
            <div class="section-heading">{html.escape(chosen)}</div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            "🎬 View Full Movie Details",
            key="view_selected_tmdb_details",
            use_container_width=True
        ):
            render_movie_details_dialog(chosen)

        recommendations = recommender.recommend(
            chosen,
            limit=100
        )

        if recommendations.empty:

            st.info("No similar movies were found.")

        else:

            recommendations = recommendations.copy()

            recommendations["year"] = recommendations["title"].apply(
                extract_year
            )

            if "genre" not in recommendations.columns:

                genre_lookup = movies.set_index("title")["genre"]

                recommendations["genre"] = (
                    recommendations["title"].map(genre_lookup)
                    .fillna("Unknown")
                )

            if year_mode_ai == "Choose a Year" and selected_year_ai is not None:

                recommendations = recommendations[
                    recommendations["year"] == selected_year_ai
                ]

            elif year_mode_ai == "Choose a Year Range" and year_range_ai:

                recommendations = recommendations[
                    recommendations["year"].between(
                        year_range_ai[0],
                        year_range_ai[1]
                    )
                ]

            elif year_mode_ai == "Unknown Year":

                recommendations = recommendations[
                    recommendations["year"].isna()
                ]

            recommendations = recommendations.head(12)

            st.divider()

            if recommendations.empty:

                st.warning(
                    "No recommendations match this release-year filter. "
                    "Try another year or select All Years."
                )

            else:

                st.markdown(
                    f'<div class="ai-results-heading"><span>✦</span> '
                    f'{len(recommendations)} discoveries for you</div>'
                    f'<div class="ai-results-subtitle">'
                    f'Curated from your starting movie · Filter: '
                    f'{html.escape(year_mode_ai)}</div>',
                    unsafe_allow_html=True
                )

                cards_per_row = 3

                for row_start in range(
                    0,
                    len(recommendations),
                    cards_per_row
                ):

                    row_movies = recommendations.iloc[
                        row_start:row_start + cards_per_row
                    ]

                    row_columns = st.columns(
                        cards_per_row,
                        gap="medium"
                    )

                    for offset, (column, (_, movie)) in enumerate(
                        zip(row_columns, row_movies.iterrows())
                    ):

                        card_index = row_start + offset

                        with column:

                            movie_card(
                                movie,
                                f"ai_recommend_{card_index}"
                            )

                            render_recommendation_ott(
                                str(movie["title"]),
                                ott_region
                            )

                            if "similarity" in movie.index:

                                score = float(movie["similarity"])
                                score = max(0.0, min(1.0, score))

                                st.progress(score)

                                st.caption(
                                    f"Similarity score: {score:.1%}"
                                )

                st.caption(
                    "Similarity scores measure text-feature similarity, "
                    "not the probability that you will enjoy a movie."
                )


# ============================================================
# WATCHLIST
# ============================================================

elif page == "❤️ Watchlist":

    section_heading(
        "YOUR PERSONAL COLLECTION",
        "Your Movie Watchlist",
        "All the movies you have saved for later."
    )

    if not st.session_state.watchlist:

        st.markdown("""
        <div class="feature-panel">
            <div style="font-size:42px;">🍿</div>
            <div class="feature-title">Your watchlist is empty</div>
            <div class="small-note">
                Explore the collection and add movies you want to watch.
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:

        saved_movies = movies[
            movies["title"].isin(st.session_state.watchlist)
        ].copy()

        saved_movies["year"] = saved_movies["title"].apply(extract_year)

        c1, c2 = st.columns(2)

        c1.metric("Movies Saved", len(saved_movies))

        known_years = saved_movies["year"].dropna()

        c2.metric(
            "Different Release Years",
            known_years.nunique()
        )

        sort_watchlist = st.selectbox(
            "Organize Watchlist",
            [
                "Recently Added",
                "Title A–Z",
                "Newest First",
                "Oldest First"
            ],
            key="watchlist_sort"
        )

        if sort_watchlist == "Recently Added":

            saved_movies["_order"] = saved_movies["title"].apply(
                lambda title: st.session_state.watchlist.index(title)
            )

            saved_movies = saved_movies.sort_values(
                "_order",
                ascending=False
            )

        elif sort_watchlist == "Title A–Z":

            saved_movies = saved_movies.sort_values("title")

        elif sort_watchlist == "Newest First":

            saved_movies = saved_movies.sort_values(
                "year",
                ascending=False,
                na_position="last"
            )

        elif sort_watchlist == "Oldest First":

            saved_movies = saved_movies.sort_values(
                "year",
                ascending=True,
                na_position="last"
            )

        render_movie_grid(saved_movies, "watchlist")

        st.divider()

        if st.button("🗑 Clear Entire Watchlist"):

            st.session_state.watchlist = []
            st.rerun()

        st.caption(
            "Note: The watchlist is session-based and may reset "
            "when the app session ends."
        )


# ============================================================
# ANALYTICS
# ============================================================

elif page == "📊 Analytics":

    section_heading(
        "DATA INTELLIGENCE",
        "Movie Analytics",
        "Explore genres, release years, and the structure of your collection."
    )

    stats = recommender.get_statistics()

    genre_counts = pd.Series(
        stats["genre_distribution"]
    ).sort_values(ascending=False)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Movies", f"{len(movies):,}")
    c2.metric("Unique Genres", len(genre_counts))
    c3.metric("Release Years", len(available_years))
    c4.metric(
        "Watchlist Movies",
        len(st.session_state.watchlist)
    )

    st.divider()

    st.markdown("### 🎭 Genre Insights")

    left, right = st.columns([1.4, 1])

    with left:

        st.markdown("#### Movies by Genre")
        st.bar_chart(genre_counts)

    with right:

        st.markdown("#### Genre Breakdown")

        for genre, count in genre_counts.items():

            percentage = count / max(1, len(movies)) * 100

            st.markdown(
                f"""
                <div style="margin:0 0 14px 0;">
                    <div style="display:flex;justify-content:space-between;">
                        <span style="color:#f5f6fa;">
                            {html.escape(str(genre))}
                        </span>
                        <span style="color:#e9b44c;font-weight:700;">
                            {count:,}
                        </span>
                    </div>
                    <div style="height:6px;background:#252e3d;border-radius:10px;margin-top:6px;">
                        <div style="height:6px;width:{min(100, percentage)}%;background:#e9b44c;border-radius:10px;"></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()

    st.markdown("### 📅 Release Year Trends")

    year_data = movies.dropna(subset=["year"]).copy()
    year_data["year"] = year_data["year"].astype(int)

    if not year_data.empty:

        yearly_counts = (
            year_data.groupby("year")
            .size()
            .sort_index()
        )

        st.markdown("#### Movies Released Over Time")
        st.line_chart(yearly_counts)

        y1, y2, y3 = st.columns(3)

        y1.metric(
            "Earliest Release",
            int(year_data["year"].min())
        )

        y2.metric(
            "Latest Release",
            int(year_data["year"].max())
        )

        y3.metric(
            "Most Represented Year",
            int(yearly_counts.idxmax())
        )

    else:

        st.info("No release-year information is available.")

    st.divider()

    st.markdown("### 🗂 Dataset Explorer")

    preview = movies.copy()

    st.dataframe(
        preview,
        use_container_width=True,
        hide_index=True,
        height=420
    )

    st.download_button(
        "⬇ Download Complete Movie Dataset",
        data=preview.to_csv(index=False).encode("utf-8"),
        file_name="cinematch_movie_dataset.csv",
        mime="text/csv"
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("""
<div class="footer">
    🎬 CINEMATCH AI
    <br>
    DISCOVER MORE · EXPLORE STORIES · FIND YOUR NEXT FAVORITE
    <br><br>
    Built with Python · Streamlit · Pandas · Scikit-learn
    <br>
    Powered by TF-IDF and Cosine Similarity
    <br>
    Movie metadata and images provided by TMDB.
</div>
""", unsafe_allow_html=True)
