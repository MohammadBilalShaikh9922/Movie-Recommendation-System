# ============================================================
# CINEMATCH AI
# PREMIUM MOVIE DISCOVERY PLATFORM
# Version 4.6 - Single-file UI Restoration
#
# This file replaces app.py only.
# Existing movie_recommender.py, tmdb_ui.py, tmdb_client.py
# and movies.csv remain unchanged.
# ============================================================

import html
import re
from pathlib import Path

import pandas as pd
import streamlit as st

from movie_recommender import MovieRecommender
from tmdb_ui import render_movie_details_dialog, render_movie_poster
from tmdb_client import get_movie_watch_providers


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="CineMatch AI | Discover Your Next Story",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# PREMIUM DESIGN SYSTEM
# ============================================================

st.markdown(
    """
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

    header[data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] { display: none; }

    .block-container {
        max-width: 1500px;
        padding-top: 1.6rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3, h4 {
        font-family: 'Space Grotesk', sans-serif !important;
        color: var(--text) !important;
    }

    p, label, span { font-family: 'DM Sans', sans-serif; }

    .brand {
        color: #f8f8fb;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 25px;
        font-weight: 800;
        letter-spacing: -.8px;
        line-height: 1.05;
    }

    .brand span { color: var(--gold-light); }
    .brand-caption {
        color: #7f8ba0;
        font-size: 8px;
        font-weight: 800;
        letter-spacing: 2.5px;
        margin-top: 7px;
    }

    div[data-testid="stHorizontalBlock"]:has(.brand) {
        align-items: center;
        gap: 18px;
        padding: 15px 20px;
        margin: 0 0 25px;
        border: 1px solid rgba(233,180,76,.24);
        border-radius: 19px;
        background: linear-gradient(115deg, rgba(25,32,46,.97), rgba(13,19,29,.96));
        box-shadow: 0 14px 42px rgba(0,0,0,.28);
    }

    div[data-testid="stHorizontalBlock"]:has(.brand) div[role="radiogroup"] {
        display: flex;
        justify-content: flex-end;
        flex-wrap: wrap;
        gap: 6px;
    }

    div[data-testid="stHorizontalBlock"]:has(.brand) div[role="radiogroup"] label {
        min-height: 37px;
        padding: 8px 12px;
        margin: 0;
        border: 1px solid transparent;
        border-radius: 10px;
        background: rgba(255,255,255,.025);
    }

    div[data-testid="stHorizontalBlock"]:has(.brand) div[role="radiogroup"] label:has(input:checked) {
        background: rgba(233,180,76,.16);
        border-color: rgba(233,180,76,.48);
    }

    div[data-testid="stHorizontalBlock"]:has(.brand) div[role="radiogroup"] label p {
        color: #c4ccda;
        font-size: 11px;
        font-weight: 700;
        white-space: nowrap;
    }

    div[data-testid="stHorizontalBlock"]:has(.brand) div[role="radiogroup"] label:has(input:checked) p {
        color: var(--gold-light);
    }

    div[data-testid="stHorizontalBlock"]:has(.brand) div[role="radiogroup"] label > div:first-child {
        display: none;
    }

    .hero, .ai-hero {
        position: relative;
        overflow: hidden;
        border-radius: 25px;
        padding: 43px 40px;
        margin-bottom: 25px;
        border: 1px solid rgba(233,180,76,.28);
        background:
            radial-gradient(circle at 84% 20%, rgba(233,180,76,.19), transparent 28%),
            linear-gradient(120deg, #192232, #0e1420 75%);
        box-shadow: 0 20px 65px rgba(0,0,0,.25);
    }

    .hero:after {
        content: "C";
        position: absolute;
        right: 7%;
        top: -75px;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 300px;
        font-weight: 800;
        color: rgba(233,180,76,.045);
        pointer-events: none;
    }

    .hero-tag, .section-label {
        color: var(--gold);
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 3px;
        margin-bottom: 11px;
    }

    .hero-title {
        position: relative;
        z-index: 1;
        color: white;
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(37px, 5vw, 62px);
        font-weight: 800;
        line-height: 1.08;
    }

    .hero-title span, .ai-hero-title span { color: var(--gold-light); }

    .hero-desc {
        position: relative;
        z-index: 1;
        max-width: 620px;
        color: #b4bdcd;
        font-size: 14px;
        line-height: 1.8;
        margin-top: 15px;
    }

    .section-heading {
        color: white;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 28px;
        font-weight: 700;
        margin-bottom: 4px;
    }

    .section-subtitle {
        color: var(--muted);
        font-size: 12px;
        line-height: 1.7;
        margin-bottom: 18px;
    }

    .feature-panel, .genre-explorer, .ai-panel {
        padding: 21px 23px;
        margin: 14px 0 19px;
        border: 1px solid rgba(233,180,76,.20);
        border-radius: 18px;
        background: linear-gradient(145deg, rgba(25,34,49,.96), rgba(15,22,34,.98));
        box-shadow: 0 12px 35px rgba(0,0,0,.16);
    }

    .feature-title {
        color: var(--gold-light);
        font-size: 19px;
        font-weight: 800;
        margin-bottom: 7px;
    }

    .small-note { color: #8995a8; font-size: 11px; }

    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #171f2e, #111722);
        border: 1px solid rgba(255,255,255,.075);
        padding: 16px;
        border-radius: 14px;
    }

    div[data-testid="stMetricValue"] {
        color: var(--gold);
        font-family: 'Space Grotesk', sans-serif;
    }

    div[data-testid="stMetricLabel"] { color: #aab4c5; }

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
        transform: translateY(-2px);
        border: none;
    }

    .stDownloadButton > button {
        background: #202a3a;
        color: white;
        border: 1px solid rgba(233,180,76,.3);
        border-radius: 10px;
    }

    .stTextInput input, .stSelectbox div[data-baseweb="select"] {
        background-color: #151d2a;
        border-radius: 10px;
    }

    .genre-tile-active .stButton > button,
    .genre-tile-idle .stButton > button {
        min-height: 68px;
        width: 100%;
        white-space: pre-wrap;
        border-radius: 13px;
        font-size: 12px;
        line-height: 1.4;
    }

    .genre-tile-active .stButton > button {
        background: linear-gradient(135deg, rgba(233,180,76,.28), rgba(214,155,50,.13));
        color: #ffe1a0;
        border: 1px solid rgba(255,212,119,.72);
    }

    .genre-tile-idle .stButton > button {
        background: linear-gradient(145deg, #1a2433, #111925);
        color: #e3e8f0;
        border: 1px solid rgba(255,255,255,.09);
    }

    .ai-hero { padding: 34px 38px; }
    .ai-hero-title {
        position: relative;
        z-index: 1;
        color: white;
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(31px, 4vw, 47px);
        font-weight: 800;
        line-height: 1.12;
    }

    .ai-hero-copy {
        position: relative;
        z-index: 1;
        max-width: 650px;
        color: #b4bfd0;
        font-size: 13px;
        line-height: 1.8;
        margin-top: 12px;
    }

    .ai-results-heading {
        color: white;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 24px;
        font-weight: 800;
        margin: 8px 0 5px;
    }

    .ai-results-heading span { color: var(--gold-light); }
    .ai-results-subtitle { color: var(--muted); font-size: 12px; margin-bottom: 17px; }

    .footer {
        text-align: center;
        color: #707c90;
        font-size: 10px;
        line-height: 2;
        padding: 30px 0 5px;
        letter-spacing: .5px;
    }

    hr { border-color: rgba(255,255,255,.09); }

    @media (max-width: 850px) {
        div[data-testid="stHorizontalBlock"]:has(.brand) {
            align-items: flex-start;
            flex-direction: column;
            gap: 12px;
        }
        div[data-testid="stHorizontalBlock"]:has(.brand) div[role="radiogroup"] {
            justify-content: flex-start;
        }
        .hero, .ai-hero { padding: 28px 22px; }
        .hero-title { font-size: 38px; }
        .section-heading { font-size: 23px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# DATA AND SESSION STATE
# ============================================================

@st.cache_resource(show_spinner="Loading the CineMatch recommendation engine...")
def load_recommender():
    return MovieRecommender("movies.csv")


try:
    recommender = load_recommender()
    movies = recommender.movies.copy()
except Exception as error:
    st.error("CineMatch could not load its movie dataset.")
    st.exception(error)
    st.stop()

if movies.empty:
    st.error("The movie dataset is empty. Please check movies.csv.")
    st.stop()

movies["title"] = movies["title"].fillna("").astype(str)
movies["genre"] = movies["genre"].fillna("Unknown").astype(str)


def extract_year(title):
    match = re.search(r"\((\d{4})\)\s*$", str(title))
    return int(match.group(1)) if match else None


movies["year"] = movies["title"].apply(extract_year)
available_years = sorted(
    movies["year"].dropna().astype(int).unique().tolist()
)

defaults = {
    "watchlist": [],
    "selected_movie": None,
    "ai_recommendations_requested": False,
    "discover_page": 1,
    "discover_genres": [],
    "discover_search": "",
    "Navigation": "🏠 Home",
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Migrate the old single-genre selection if the app session has it.
if "discover_genre" in st.session_state and not st.session_state["discover_genres"]:
    old_genre = st.session_state.get("discover_genre", "All Genres")
    if old_genre and old_genre != "All Genres":
        st.session_state["discover_genres"] = [old_genre]


# ============================================================
# SHARED HELPERS
# ============================================================

def section_heading(kicker, heading, subtitle=""):
    st.markdown(
        f"""
        <div style="margin:8px 0 20px;">
            <div class="section-label">{html.escape(str(kicker))}</div>
            <div class="section-heading">{html.escape(str(heading))}</div>
            <div class="section-subtitle">{html.escape(str(subtitle))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def select_ai_movie(title):
    st.session_state["selected_movie"] = str(title)
    st.session_state["ai_recommendations_requested"] = False


def clear_ai_movie_selection():
    st.session_state["selected_movie"] = None
    st.session_state["ai_recommendations_requested"] = False


def toggle_discover_genre(genre):
    selected = list(st.session_state.get("discover_genres", []))
    if genre in selected:
        selected.remove(genre)
    else:
        selected.append(genre)
    st.session_state["discover_genres"] = selected
    st.session_state["discover_page"] = 1


def reset_discover_filters():
    st.session_state["discover_genres"] = []
    st.session_state["discover_search"] = ""
    st.session_state["discover_page"] = 1


def apply_genre_filter(data, selected_genres):
    if isinstance(selected_genres, str):
        selected_genres = [] if selected_genres == "All Genres" else [selected_genres]

    selected = [str(item).strip().lower() for item in (selected_genres or []) if str(item).strip()]
    if not selected:
        return data

    # Match any selected genre; this is an OR-style multi-genre filter.
    pattern = "|".join(re.escape(item) for item in selected)
    return data[data["genre"].str.lower().str.contains(pattern, na=False)].copy()


def render_recommendation_ott(title, region="IN"):
    try:
        providers = get_movie_watch_providers(title, region)
    except Exception:
        providers = {}

    if not isinstance(providers, dict) or not providers:
        st.caption("Streaming availability is not listed for this region.")
        return

    categories = [
        ("flatrate", "Stream"),
        ("free", "Free"),
        ("ads", "With ads"),
        ("rent", "Rent"),
        ("buy", "Buy"),
    ]

    found = False
    for key, label in categories:
        entries = providers.get(key, [])
        names = [
            str(item.get("provider_name"))
            for item in entries
            if isinstance(item, dict) and item.get("provider_name")
        ]
        if names:
            found = True
            st.caption(f"**{label}:** " + " · ".join(names))

    link = providers.get("link")
    if link:
        st.markdown(f"[View streaming options]({link})")
    elif not found:
        st.caption("No streaming providers were returned for this title.")


def movie_card(movie, key_prefix):
    title = str(movie.get("title", "Untitled"))
    year = movie.get("year", extract_year(title))
    genre = str(movie.get("genre", "Unknown") or "Unknown")
    saved = title in st.session_state["watchlist"]

    with st.container(border=True):
        render_movie_poster(title)

        st.markdown(
            f"""
            <div style="min-height:58px;text-align:center;padding:0 3px;">
                <div style="font-size:14px;font-weight:750;color:#f5f6fa;">
                    {html.escape(title)}
                </div>
                <div style="font-size:10px;color:#aab3c2;margin-top:5px;">
                    {html.escape(str(year or "Year unknown"))}
                    &nbsp;·&nbsp; {html.escape(genre)}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            "✓ Saved to Watchlist" if saved else "＋ Add to Watchlist",
            key=f"{key_prefix}_watchlist",
            use_container_width=True,
        ):
            if saved:
                st.session_state["watchlist"] = [
                    item for item in st.session_state["watchlist"] if item != title
                ]
            else:
                st.session_state["watchlist"].append(title)
            st.rerun()

        if st.button(
            "View Movie Details",
            key=f"{key_prefix}_details",
            use_container_width=True,
        ):
            render_movie_details_dialog(title)


def render_movie_grid(data, key_prefix, columns_per_row=3):
    if data is None or data.empty:
        st.info("No movies are available to display.")
        return

    for row_start in range(0, len(data), columns_per_row):
        row_data = data.iloc[row_start:row_start + columns_per_row]
        columns = st.columns(columns_per_row, gap="medium")
        for offset, (_, movie) in enumerate(row_data.iterrows()):
            with columns[offset]:
                movie_card(movie, f"{key_prefix}_{row_start + offset}")


def get_genre_list():
    genres = set()
    for value in movies["genre"].dropna():
        for genre in str(value).replace("|", ",").split(","):
            cleaned = genre.strip()
            if cleaned and cleaned.lower() != "unknown":
                genres.add(cleaned)
    return sorted(genres)


# ============================================================
# TOP NAVIGATION
# ============================================================

nav_left, nav_right = st.columns([1.05, 4.2], vertical_alignment="center")

with nav_left:
    st.markdown(
        """
        <div class="brand">CINE<span>MATCH</span> AI</div>
        <div class="brand-caption">YOUR PERSONAL MOVIE DISCOVERY STUDIO</div>
        """,
        unsafe_allow_html=True,
    )

with nav_right:
    page = st.radio(
        "Navigation",
        [
            "🏠 Home",
            "🎞️ Discover",
            "🤖 AI Recommendations",
            "❤️ Watchlist",
            "📊 Analytics",
        ],
        horizontal=True,
        label_visibility="collapsed",
        key="Navigation",
    )


# ============================================================
# HOME
# ============================================================

if page == "🏠 Home":
    st.markdown(
        """
        <div class="hero">
            <div class="hero-tag">WELCOME TO CINEMATCH AI</div>
            <div class="hero-title">Your next great<br><span>movie night starts here.</span></div>
            <div class="hero-desc">
                Explore a world of stories, discover films by genre, and let
                intelligent recommendations help you find something worth watching.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Movies in Collection", f"{len(movies):,}")
    c2.metric("Genres", len(get_genre_list()))
    c3.metric("Release Years", len(available_years))
    c4.metric("Your Watchlist", len(st.session_state["watchlist"]))

    st.divider()
    section_heading(
        "A LITTLE INSPIRATION",
        "Explore the collection",
        "A hand-picked starting point from the movies available in your dataset.",
    )

    featured = movies.sample(min(6, len(movies)), random_state=17).copy()
    featured["year"] = featured["title"].apply(extract_year)
    render_movie_grid(featured, "home_featured")

    st.markdown(
        """
        <div class="feature-panel">
            <div class="feature-title">Not sure what to watch?</div>
            <div class="small-note">
                Open AI Recommendations, search for a movie you already love,
                and discover similar titles from your collection.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# DISCOVER
# ============================================================

elif page == "🎞️ Discover":
    section_heading(
        "EXPLORE YOUR NEXT FAVOURITE",
        "Discover Movies",
        "Search the collection, combine genres, and browse titles that match your mood.",
    )

    st.markdown(
        """
        <div class="genre-explorer">
            <div class="section-label">GENRE EXPLORER</div>
            <div class="feature-title">What are you in the mood for?</div>
            <div class="small-note">
                Select one or more genres. Movies matching at least one selected
                genre will appear below.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    all_genres = get_genre_list()
    genre_columns = st.columns(4, gap="small")

    for index, genre in enumerate(all_genres):
        with genre_columns[index % 4]:
            active = genre in st.session_state["discover_genres"]
            st.markdown(
                '<div class="genre-tile-active">' if active
                else '<div class="genre-tile-idle">',
                unsafe_allow_html=True,
            )
            st.button(
                ("✓ " if active else "＋ ") + genre,
                key=f"genre_toggle_{index}",
                use_container_width=True,
                on_click=toggle_discover_genre,
                args=(genre,),
            )
            st.markdown("</div>", unsafe_allow_html=True)

    selected_genres = st.session_state["discover_genres"]
    if selected_genres:
        st.caption("Selected: " + " · ".join(selected_genres))
    else:
        st.caption("All genres are currently included.")

    search_query = st.text_input(
        "Search the movie collection",
        placeholder="Search by movie title or keyword...",
        key="discover_search",
    )

    filtered = movies.copy()
    if search_query.strip():
        filtered = filtered[
            filtered["title"].str.contains(re.escape(search_query.strip()), case=False, na=False)
            | filtered["genre"].str.contains(re.escape(search_query.strip()), case=False, na=False)
        ]

    filtered = apply_genre_filter(filtered, selected_genres)
    filtered["year"] = filtered["title"].apply(extract_year)

    filter_col1, filter_col2, filter_col3 = st.columns([1.4, 1.4, 1])
    with filter_col1:
        year_mode = st.selectbox(
            "Release year",
            ["All Years", "Choose a Year", "Unknown Year"],
            key="discover_year_mode",
        )
    with filter_col2:
        sort_mode = st.selectbox(
            "Sort results",
            ["Title A–Z", "Newest First", "Oldest First"],
            key="discover_sort_mode",
        )
    with filter_col3:
        page_size = st.selectbox(
            "Movies per page",
            [6, 9, 12, 18],
            index=1,
            key="discover_page_size",
        )

    if year_mode == "Choose a Year" and available_years:
        chosen_year = st.selectbox(
            "Choose release year",
            sorted(available_years, reverse=True),
            key="discover_selected_year",
        )
        filtered = filtered[filtered["year"] == chosen_year]
    elif year_mode == "Unknown Year":
        filtered = filtered[filtered["year"].isna()]

    if sort_mode == "Title A–Z":
        filtered = filtered.sort_values("title")
    elif sort_mode == "Newest First":
        filtered = filtered.sort_values("year", ascending=False, na_position="last")
    else:
        filtered = filtered.sort_values("year", ascending=True, na_position="last")

    total = len(filtered)
    total_pages = max(1, (total + page_size - 1) // page_size)
    current_page = min(max(1, st.session_state["discover_page"]), total_pages)
    st.session_state["discover_page"] = current_page

    st.markdown(f"**{total:,} movie(s) found**")
    if total == 0:
        st.info("No movies match these filters. Try changing your search or genres.")
    else:
        start = (current_page - 1) * page_size
        render_movie_grid(filtered.iloc[start:start + page_size], "discover")

        prev_col, page_col, next_col = st.columns([1, 2, 1])
        with prev_col:
            if st.button("← Previous", disabled=current_page <= 1, use_container_width=True):
                st.session_state["discover_page"] -= 1
                st.rerun()
        with page_col:
            st.markdown(
                f'<div style="text-align:center;padding:9px;color:#aab4c5;">'
                f'Page <b style="color:#ffd477;">{current_page}</b> of {total_pages}</div>',
                unsafe_allow_html=True,
            )
        with next_col:
            if st.button("Next →", disabled=current_page >= total_pages, use_container_width=True):
                st.session_state["discover_page"] += 1
                st.rerun()


# ============================================================
# AI RECOMMENDATIONS
# ============================================================

elif page == "🤖 AI Recommendations":
    st.markdown(
        """
        <div class="ai-hero">
            <div class="section-label">CINEMATIC INTELLIGENCE · YOUR NEXT WATCH STARTS HERE</div>
            <div class="ai-hero-title">Find your next <span>favourite story.</span></div>
            <div class="ai-hero-copy">
                Tell CineMatch what you loved. The content-based recommendation
                engine explores movie similarities and brings your next discoveries
                into one place.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="ai-panel">
            <div class="section-label">01 / CHOOSE YOUR INSPIRATION</div>
            <div class="feature-title">Which movie should we start with?</div>
            <div class="small-note">
                Search the collection and select a title to build recommendations around it.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    ai_query = st.text_input(
        "Search movies",
        placeholder="Type a movie title — e.g. Interstellar, The Dark Knight...",
        key="ai_movie_search_query",
    )

    if ai_query.strip():
        matches = movies[
            movies["title"].str.contains(re.escape(ai_query.strip()), case=False, na=False)
        ].head(10)

        if matches.empty:
            st.info("No matching movie found. Try another title.")
        else:
            st.caption(f"{len(matches)} matching title(s) — choose one:")
            result_cols = st.columns(2)
            for index, (_, result) in enumerate(matches.iterrows()):
                title = str(result["title"])
                with result_cols[index % 2]:
                    st.button(
                        f"🎬 {title}",
                        key=f"ai_search_result_{index}",
                        use_container_width=True,
                        on_click=select_ai_movie,
                        args=(title,),
                    )

    chosen_existing = st.session_state.get("selected_movie")
    if chosen_existing:
        st.markdown(
            f"""
            <div class="feature-panel">
                <div class="section-label">YOUR STARTING MOVIE IS SELECTED</div>
                <div class="feature-title">🎞️ {html.escape(chosen_existing)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button("✕ Change selected movie", on_click=clear_ai_movie_selection)

    st.markdown(
        """
        <div class="ai-panel">
            <div class="section-label">02 / PERSONALISE YOUR DISCOVERIES</div>
            <div class="feature-title">Fine-tune your movie night</div>
            <div class="small-note">
                Set a release period and choose the country for streaming availability.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    year_mode_ai = st.selectbox(
        "Release year",
        ["All Years", "Choose a Year", "Choose a Year Range", "Unknown Year"],
        key="ai_year_mode",
    )

    selected_year_ai = None
    year_range_ai = None

    if year_mode_ai == "Choose a Year" and available_years:
        selected_year_ai = st.selectbox(
            "Select a release year",
            sorted(available_years, reverse=True),
            key="ai_selected_year",
        )
    elif year_mode_ai == "Choose a Year Range" and available_years:
        year_range_ai = st.slider(
            "Select a release period",
            min_value=min(available_years),
            max_value=max(available_years),
            value=(min(available_years), max(available_years)),
            key="ai_year_range",
        )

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
        key="ai_ott_country",
    )
    ott_region = ott_regions[ott_country]

    if st.button(
        "✨ Discover Similar Movies",
        use_container_width=True,
        key="generate_ai_recommendations",
    ):
        if not st.session_state.get("selected_movie"):
            st.warning("Search for a movie and select one first.")
        else:
            st.session_state["ai_recommendations_requested"] = True

    chosen = (
        st.session_state.get("selected_movie")
        if st.session_state.get("ai_recommendations_requested")
        else None
    )

    if chosen:
        st.divider()
        section_heading("YOUR SELECTED MOVIE", chosen, "Your recommendations are based on this title.")

        if st.button("🎬 View Full Movie Details", key="view_selected_tmdb_details"):
            render_movie_details_dialog(chosen)

        recommendations = recommender.recommend(chosen, limit=100)
        if recommendations.empty:
            st.info("No similar movies were found.")
        else:
            recommendations = recommendations.copy()
            recommendations["year"] = recommendations["title"].apply(extract_year)

            if year_mode_ai == "Choose a Year" and selected_year_ai is not None:
                recommendations = recommendations[recommendations["year"] == selected_year_ai]
            elif year_mode_ai == "Choose a Year Range" and year_range_ai:
                recommendations = recommendations[
                    recommendations["year"].between(year_range_ai[0], year_range_ai[1])
                ]
            elif year_mode_ai == "Unknown Year":
                recommendations = recommendations[recommendations["year"].isna()]

            recommendations = recommendations.head(12)

            if recommendations.empty:
                st.warning("No recommendations match this release-year filter. Try All Years.")
            else:
                st.markdown(
                    f'<div class="ai-results-heading"><span>✦</span> '
                    f'{len(recommendations)} discoveries for you</div>'
                    f'<div class="ai-results-subtitle">Content-based similarity · '
                    f'{html.escape(year_mode_ai)}</div>',
                    unsafe_allow_html=True,
                )

                for row_start in range(0, len(recommendations), 3):
                    row_data = recommendations.iloc[row_start:row_start + 3]
                    columns = st.columns(3, gap="medium")
                    for offset, (_, movie) in enumerate(row_data.iterrows()):
                        with columns[offset]:
                            movie_card(movie, f"ai_recommend_{row_start + offset}")
                            render_recommendation_ott(str(movie["title"]), ott_region)
                            if "similarity" in movie.index:
                                score = max(0.0, min(1.0, float(movie["similarity"])))
                                st.progress(score)
                                st.caption(f"Similarity score: {score:.1%}")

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
        "All the movies you have saved for later.",
    )

    if not st.session_state["watchlist"]:
        st.markdown(
            """
            <div class="feature-panel">
                <div style="font-size:40px;">🍿</div>
                <div class="feature-title">Your watchlist is empty</div>
                <div class="small-note">
                    Explore the collection and add movies you want to watch.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        saved_movies = movies[movies["title"].isin(st.session_state["watchlist"])].copy()
        saved_movies["year"] = saved_movies["title"].apply(extract_year)

        c1, c2 = st.columns(2)
        c1.metric("Movies Saved", len(saved_movies))
        c2.metric("Different Release Years", saved_movies["year"].nunique())

        sort_watchlist = st.selectbox(
            "Organize watchlist",
            ["Recently Added", "Title A–Z", "Newest First", "Oldest First"],
            key="watchlist_sort",
        )

        if sort_watchlist == "Recently Added":
            saved_movies["_order"] = saved_movies["title"].apply(
                lambda title: st.session_state["watchlist"].index(title)
            )
            saved_movies = saved_movies.sort_values("_order", ascending=False)
        elif sort_watchlist == "Title A–Z":
            saved_movies = saved_movies.sort_values("title")
        elif sort_watchlist == "Newest First":
            saved_movies = saved_movies.sort_values("year", ascending=False, na_position="last")
        else:
            saved_movies = saved_movies.sort_values("year", ascending=True, na_position="last")

        render_movie_grid(saved_movies, "watchlist")
        st.divider()

        if st.button("🗑 Clear Entire Watchlist"):
            st.session_state["watchlist"] = []
            st.rerun()

        st.caption("The watchlist is session-based and may reset when the app session ends.")


# ============================================================
# ANALYTICS
# ============================================================

elif page == "📊 Analytics":
    section_heading(
        "DATA INTELLIGENCE",
        "Movie Analytics",
        "Explore genres, release years, and the structure of your collection.",
    )

    stats = recommender.get_statistics()
    genre_counts = pd.Series(stats["genre_distribution"]).sort_values(ascending=False)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Movies", f"{len(movies):,}")
    c2.metric("Unique Genres", len(genre_counts))
    c3.metric("Release Years", len(available_years))
    c4.metric("Watchlist Movies", len(st.session_state["watchlist"]))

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
                <div style="margin:0 0 13px;">
                    <div style="display:flex;justify-content:space-between;">
                        <span style="color:#f5f6fa;">{html.escape(str(genre))}</span>
                        <span style="color:#e9b44c;font-weight:700;">{count:,}</span>
                    </div>
                    <div style="height:6px;background:#252e3d;border-radius:10px;margin-top:6px;">
                        <div style="height:6px;width:{min(100, percentage)}%;background:#e9b44c;border-radius:10px;"></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()
    st.markdown("### 📅 Release Year Trends")
    year_data = movies.dropna(subset=["year"]).copy()
    if not year_data.empty:
        year_data["year"] = year_data["year"].astype(int)
        yearly_counts = year_data.groupby("year").size().sort_index()
        st.line_chart(yearly_counts)

        y1, y2, y3 = st.columns(3)
        y1.metric("Earliest Release", int(year_data["year"].min()))
        y2.metric("Latest Release", int(year_data["year"].max()))
        y3.metric("Most Represented Year", int(yearly_counts.idxmax()))
    else:
        st.info("No release-year information is available.")

    st.divider()
    st.markdown("### 🗂 Dataset Explorer")
    st.dataframe(movies, use_container_width=True, hide_index=True, height=420)
    st.download_button(
        "⬇ Download Complete Movie Dataset",
        data=movies.to_csv(index=False).encode("utf-8"),
        file_name="cinematch_movie_dataset.csv",
        mime="text/csv",
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        🎬 CINEMATCH AI<br>
        DISCOVER MORE · EXPLORE STORIES · FIND YOUR NEXT FAVOURITE<br><br>
        Built with Python · Streamlit · Pandas · Scikit-learn<br>
        Powered by TF-IDF and Cosine Similarity<br>
        Movie metadata and images provided by TMDB.
    </div>
    """,
    unsafe_allow_html=True,
)
