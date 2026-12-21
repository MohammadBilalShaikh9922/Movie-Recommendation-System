
# ============================================================
# CINEMATCH AI
# INTELLIGENT MOVIE DISCOVERY PLATFORM
# Version 3.2 — Year-wise Movie Discovery
# ============================================================

import html
import math
import re
from pathlib import Path

import pandas as pd
import streamlit as st

from movie_recommender import MovieRecommender


st.set_page_config(
    page_title="CineMatch AI | Movie Discovery",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #080a10;
    --panel: #111520;
    --accent: #e9b44c;
    --text: #f4f5f8;
    --muted: #9299aa;
}

.stApp {
    background:
        radial-gradient(ellipse at 15% 0%, rgba(233,180,76,0.09), transparent 35%),
        radial-gradient(ellipse at 90% 15%, rgba(91,105,180,0.10), transparent 35%),
        var(--bg);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: white !important;
}

[data-testid="stSidebar"] {
    background: #0d111b;
    border-right: 1px solid rgba(255,255,255,0.07);
}

.hero {
    background: linear-gradient(110deg, rgba(16,21,33,0.98), rgba(28,31,43,0.88));
    border: 1px solid rgba(233,180,76,0.22);
    border-radius: 24px;
    padding: 38px 40px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
}

.hero-tag, .section-label {
    color: #e9b44c;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2.5px;
    margin-bottom: 10px;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(34px, 5vw, 58px);
    line-height: 1.08;
    font-weight: 800;
    color: white;
}

.hero-title span {
    color: #e9b44c;
}

.hero-desc, .section-subtitle {
    color: #aeb5c5;
    font-size: 14px;
    line-height: 1.7;
}

.section-heading {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 27px;
    font-weight: 700;
    color: white;
    margin-bottom: 5px;
}

.movie-card {
    background: linear-gradient(145deg, #171d2a, #101520);
    border: 1px solid rgba(255,255,255,0.075);
    border-radius: 16px;
    padding: 19px;
    min-height: 145px;
    transition: all 0.25s ease;
    margin-bottom: 8px;
}

.movie-card:hover {
    border-color: rgba(233,180,76,0.55);
    transform: translateY(-3px);
}

.movie-icon {
    font-size: 27px;
    margin-bottom: 10px;
}

.movie-title {
    font-size: 16px;
    font-weight: 700;
    color: white;
    margin-bottom: 9px;
    overflow-wrap: anywhere;
}

.movie-genre {
    display: inline-block;
    background: rgba(233,180,76,0.12);
    border: 1px solid rgba(233,180,76,0.2);
    color: #e9b44c;
    padding: 5px 10px;
    border-radius: 30px;
    font-size: 10px;
    font-weight: 700;
}

.movie-year {
    display: inline-block;
    color: #aeb5c5;
    font-size: 11px;
    margin-top: 9px;
}

.feature-panel {
    background: linear-gradient(130deg, #191f2d, #111520);
    border: 1px solid rgba(233,180,76,0.17);
    border-radius: 18px;
    padding: 22px;
    margin-bottom: 15px;
}

div[data-testid="stMetric"] {
    background: #141a26;
    border: 1px solid rgba(255,255,255,0.07);
    padding: 17px;
    border-radius: 14px;
}

div[data-testid="stMetricValue"] {
    color: #e9b44c;
}

.stButton > button {
    background: linear-gradient(110deg, #e9b44c, #d69b32);
    color: #151515;
    border: none;
    border-radius: 9px;
    font-weight: 800;
    padding: 9px 17px;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: #f4c86f;
    color: #111;
    border: none;
    transform: translateY(-1px);
}

.stTextInput input,
.stSelectbox div[data-baseweb="select"] {
    background-color: #151b28;
    border-radius: 10px;
}

.footer {
    text-align: center;
    color: #70798b;
    font-size: 12px;
    padding: 25px 0 5px;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# LOAD MACHINE LEARNING ENGINE
# ============================================================

@st.cache_resource
def load_recommender():
    dataset_path = Path(__file__).resolve().parent / "movies.csv"
    return MovieRecommender(str(dataset_path))


try:
    recommender = load_recommender()
    movies = recommender.movies[["title", "genre"]].copy()

except Exception as error:
    st.error(
        "Unable to initialize the CineMatch AI engine. "
        "Please check your dataset and dependencies."
    )
    st.exception(error)
    st.stop()


if movies.empty:
    st.error("Your movie dataset is empty.")
    st.stop()


# ============================================================
# EXTRACT RELEASE YEAR FROM MOVIE TITLE
# ============================================================

def extract_year(title):
    """
    Extract a four-digit release year from titles such as:
    Toy Story (1995)
    Jumanji (1995)
    """
    match = re.search(r"\((18|19|20)\d{2}\)\s*$", str(title))

    if match:
        return int(match.group(0).strip("() "))

    return None


movies["year"] = movies["title"].apply(extract_year)

available_years = sorted(
    movies["year"].dropna().astype(int).unique().tolist()
)


# ============================================================
# SESSION STATE
# ============================================================

if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

if "selected_movie" not in st.session_state:
    st.session_state.selected_movie = None


# ============================================================
# REUSABLE MOVIE CARD
# ============================================================

def movie_card(movie, key, show_add=True):

    title = str(movie["title"])
    genre = str(movie["genre"])

    year = movie.get("year")

    year_text = (
        str(int(year))
        if pd.notna(year)
        else "Year unavailable"
    )

    st.markdown(
        f"""
        <div class="movie-card">
            <div class="movie-icon">🎬</div>
            <div class="movie-title">{html.escape(title)}</div>
            <span class="movie-genre">{html.escape(genre)}</span>
            <div class="movie-year">📅 {html.escape(year_text)}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if show_add:

        if title in st.session_state.watchlist:

            if st.button(
                "✓ Saved",
                key=f"saved_{key}",
                use_container_width=True
            ):
                st.session_state.watchlist.remove(title)
                st.rerun()

        else:

            if st.button(
                "＋ Watchlist",
                key=f"add_{key}",
                use_container_width=True
            ):
                st.session_state.watchlist.append(title)
                st.rerun()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("""
    <div style="padding:5px 0 25px;">
        <div style="font-size:34px;">🎬</div>
        <div style="font-size:24px;font-weight:800;color:white;">
            CINE<span style="color:#e9b44c;">MATCH</span>
        </div>
        <div style="font-size:10px;letter-spacing:3px;color:#8992a4;">
            AI MOVIE DISCOVERY
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Navigation")

    page = st.radio(
        "Explore",
        [
            "🏠 Home",
            "🔎 Discover Movies",
            "🤖 AI Recommendations",
            "❤️ My Watchlist",
            "📊 Analytics"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### Your Collection")
    st.metric("Saved Movies", len(st.session_state.watchlist))
    st.caption("Your personal movie discovery space.")


# ============================================================
# HOME
# ============================================================

if page == "🏠 Home":

    st.markdown("""
    <div class="hero">
        <div class="hero-tag">YOUR NEXT FAVORITE MOVIE STARTS HERE</div>
        <div class="hero-title">
            Discover Movies.<br>
            Find Your <span>Next Story.</span>
        </div>
        <div class="hero-desc">
            Explore movies, discover similar titles, and build
            your personal watchlist with CineMatch AI.
        </div>
    </div>
    """, unsafe_allow_html=True)

    stats = recommender.get_statistics()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Movies", f"{stats['total_movies']:,}")
    c2.metric("Genres", stats["total_genres"])
    c3.metric("Watchlist", len(st.session_state.watchlist))
    c4.metric("AI Engine", "Active")

    st.write("")

    st.markdown("""
    <div class="section-label">START EXPLORING</div>
    <div class="section-heading">Your Movie Universe</div>
    <div class="section-subtitle">
        Discover titles from your movie collection.
    </div>
    """, unsafe_allow_html=True)

    sample = movies.head(6)
    cols = st.columns(3)

    for i, (_, movie) in enumerate(sample.iterrows()):
        with cols[i % 3]:
            movie_card(movie, f"home_{i}")

    st.write("")

    st.markdown("""
    <div class="feature-panel">
        <div style="font-size:23px;color:#e9b44c;font-weight:700;">
            ✨ Powered by Machine Learning
        </div>
        <p style="color:#aeb5c5;">
            Discover similar movies using TF-IDF feature extraction
            and cosine similarity.
        </p>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# DISCOVER MOVIES — SEARCH + GENRE + YEAR
# ============================================================

elif page == "🔎 Discover Movies":

    st.markdown("""
    <div class="section-label">EXPLORE THE COLLECTION</div>
    <div class="section-heading">Discover Movies</div>
    <div class="section-subtitle">
        Search movies and filter your collection by genre and release year.
    </div>
    """, unsafe_allow_html=True)

    query = st.text_input(
        "Search movies",
        placeholder="Enter a movie title or genre..."
    )

    # Genre filter
    genres = ["All Genres"] + recommender.get_genres()

    selected_genre = st.selectbox(
        "Select genre",
        genres
    )

    # Year filter
    year_options = [
        "All Years",
        "Select Year",
        "Select Year Range",
        "Unknown Year"
    ]

    year_mode = st.selectbox(
        "Filter by release year",
        year_options
    )

    selected_year = None

    if year_mode == "Select Year":

        selected_year = st.selectbox(
            "Choose release year",
            sorted(available_years, reverse=True)
        )

    elif year_mode == "Select Year Range":

        if available_years:

            min_year = min(available_years)
            max_year = max(available_years)

            year_range = st.slider(
                "Choose year range",
                min_value=min_year,
                max_value=max_year,
                value=(min_year, max_year),
                step=1
            )

    # Start with search results
    filtered = recommender.search_movies(query).copy()

    # Add year information
    filtered["year"] = filtered["title"].apply(extract_year)

    # Apply genre filter
    if selected_genre != "All Genres":

        filtered = filtered[
            filtered["genre"].fillna("").apply(
                lambda value: selected_genre in [
                    item.strip()
                    for item in str(value).split(",")
                ]
            )
        ]

    # Apply year filter
    if year_mode == "Select Year" and selected_year is not None:

        filtered = filtered[
            filtered["year"] == selected_year
        ]

    elif year_mode == "Select Year Range":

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

    st.write("")

    st.markdown(
        f"**{len(filtered):,} movies found**"
    )

    if filtered.empty:

        st.info(
            "No movies found with these filters. "
            "Try changing the genre, year, or search."
        )

    else:

        # Pagination
        page_size = 60

        total_pages = max(
            1,
            math.ceil(len(filtered) / page_size)
        )

        page_number = st.number_input(
            "Page",
            min_value=1,
            max_value=total_pages,
            value=1,
            step=1,
            help=f"Showing up to {page_size} movies per page."
        )

        start_index = (int(page_number) - 1) * page_size

        page_movies = filtered.iloc[
            start_index:start_index + page_size
        ]

        st.caption(
            f"Showing {start_index + 1:,}–"
            f"{start_index + len(page_movies):,} "
            f"of {len(filtered):,} results"
        )

        cols = st.columns(3)

        for i, (_, movie) in enumerate(page_movies.iterrows()):

            with cols[i % 3]:

                movie_card(
                    movie,
                    f"discover_{start_index + i}"
                )


# ============================================================
# AI RECOMMENDATIONS
# ============================================================

elif page == "🤖 AI Recommendations":

    st.markdown("""
    <div class="section-label">INTELLIGENT DISCOVERY</div>
    <div class="section-heading">AI Movie Recommendations</div>
    <div class="section-subtitle">
        Let machine learning help you discover your next movie.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="feature-panel">
        <div style="font-size:21px;font-weight:700;color:#e9b44c;">
            🧠 CineMatch Recommendation Engine
        </div>
        <p style="color:#aeb5c5;">
            Our content-based recommendation model uses TF-IDF
            vectorization and cosine similarity to compare
            movie titles and genres.
        </p>
    </div>
    """, unsafe_allow_html=True)

    selected_movie = st.selectbox(
        "Choose a movie you like",
        movies["title"].tolist()
    )

    if st.button(
        "✨ Generate AI Recommendations",
        use_container_width=True
    ):
        st.session_state.selected_movie = selected_movie

    if st.session_state.selected_movie:

        chosen = st.session_state.selected_movie

        st.divider()

        st.markdown(
            f"""
            <div class="section-label">YOUR SELECTED MOVIE</div>
            <div class="section-heading">
                Recommendations based on {html.escape(chosen)}
            </div>
            """,
            unsafe_allow_html=True
        )

        recommendations = recommender.recommend(
            chosen,
            limit=9
        )

        if recommendations.empty:

            st.info("No similar movies were found in your dataset.")

        else:

            cols = st.columns(3)

            for i, (_, movie) in enumerate(
                recommendations.iterrows()
            ):

                with cols[i % 3]:

                    movie_card(movie, f"recommend_{i}")

                    st.caption(
                        f"Model similarity: {movie['similarity']:.1%}"
                    )

            st.caption(
                "Similarity is based on movie title and genre text. "
                "It is not a prediction of personal enjoyment."
            )


# ============================================================
# WATCHLIST
# ============================================================

elif page == "❤️ My Watchlist":

    st.markdown("""
    <div class="section-label">YOUR PERSONAL COLLECTION</div>
    <div class="section-heading">My Watchlist ❤️</div>
    <div class="section-subtitle">
        Movies you have saved for later.
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.watchlist:

        st.markdown("""
        <div class="feature-panel">
            <div style="font-size:38px;">🍿</div>
            <div style="font-size:21px;font-weight:700;">
                Your watchlist is waiting.
            </div>
            <p style="color:#aeb5c5;">
                Explore movies and save your favorites here.
            </p>
        </div>
        """, unsafe_allow_html=True)

    else:

        st.metric("Movies Saved", len(st.session_state.watchlist))

        saved_movies = movies[
            movies["title"].isin(st.session_state.watchlist)
        ].copy()

        saved_movies["year"] = saved_movies["title"].apply(extract_year)

        cols = st.columns(3)

        for i, (_, movie) in enumerate(saved_movies.iterrows()):

            with cols[i % 3]:
                movie_card(movie, f"watchlist_{i}")

        if st.button("Clear Entire Watchlist"):
            st.session_state.watchlist = []
            st.rerun()


# ============================================================
# ANALYTICS
# ============================================================

elif page == "📊 Analytics":

    st.markdown("""
    <div class="section-label">DATA INSIGHTS</div>
    <div class="section-heading">Movie Analytics Dashboard</div>
    <div class="section-subtitle">
        Explore the structure of your movie dataset.
    </div>
    """, unsafe_allow_html=True)

    stats = recommender.get_statistics()

    genre_counts = pd.Series(
        stats["genre_distribution"]
    ).sort_values(ascending=False)

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Movies", f"{stats['total_movies']:,}")
    c2.metric("Unique Genres", stats["total_genres"])

    c3.metric(
        "Largest Genre",
        genre_counts.index[0]
        if not genre_counts.empty else "N/A"
    )

    st.write("")

    left, right = st.columns([1.5, 1])

    with left:

        st.markdown("### Movies by Genre")
        st.bar_chart(genre_counts)

    with right:

        st.markdown("### Genre Distribution")

        for genre, count in genre_counts.items():

            percentage = count / len(movies) * 100

            st.markdown(
                f"""
                <div style="margin-bottom:15px;">
                    <div style="display:flex;justify-content:space-between;">
                        <span style="color:#f4f5f8;">
                            {html.escape(str(genre))}
                        </span>
                        <span style="color:#e9b44c;">
                            {count} ({percentage:.1f}%)
                        </span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()

    st.markdown("### Dataset Preview")

    preview = movies.copy()
    preview["year"] = preview["title"].apply(extract_year)

    st.dataframe(
        preview,
        use_container_width=True,
        hide_index=True,
        height=400
    )

    st.download_button(
        "⬇ Download Movie Dataset",
        data=preview.to_csv(index=False).encode("utf-8"),
        file_name="cinematch_movies.csv",
        mime="text/csv"
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("""
<div class="footer">
    🎬 CINEMATCH AI · DISCOVER YOUR NEXT FAVORITE STORY
    <br><br>
    Built with Python, Streamlit and Scikit-learn
    <br>
    Powered by TF-IDF and Cosine Similarity
</div>
""", unsafe_allow_html=True)
