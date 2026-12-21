
import html
import re
from pathlib import Path

import pandas as pd
import streamlit as st


# ============================================================
# CINEMATCH AI — MOVIE DISCOVERY & RECOMMENDATION PLATFORM
# Version 2.0
# ============================================================

st.set_page_config(
    page_title="CineMatch AI | Movie Discovery",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM STYLING
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #080a10;
    --panel: #111520;
    --panel2: #171d2a;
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
    color: var(--text) !important;
}

p, label, span {
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background: #0d111b;
    border-right: 1px solid rgba(255,255,255,0.07);
}

[data-testid="stSidebar"] .block-container {
    padding-top: 2rem;
}

.hero {
    background:
        linear-gradient(110deg, rgba(16,21,33,0.98), rgba(28,31,43,0.88)),
        radial-gradient(circle at 90% 50%, rgba(233,180,76,0.18), transparent 35%);
    border: 1px solid rgba(233,180,76,0.22);
    border-radius: 24px;
    padding: 38px 40px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
}

.hero::after {
    content: "CINEMA";
    position: absolute;
    right: 25px;
    bottom: -30px;
    font-size: 100px;
    font-weight: 800;
    color: rgba(255,255,255,0.025);
    letter-spacing: 8px;
}

.hero-tag {
    color: #e9b44c;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 3px;
    margin-bottom: 12px;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(34px, 5vw, 58px);
    line-height: 1.05;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 12px;
}

.hero-title span {
    color: #e9b44c;
}

.hero-desc {
    color: #aeb5c5;
    font-size: 15px;
    max-width: 650px;
    line-height: 1.7;
}

.section-label {
    color: #e9b44c;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2.5px;
    margin-bottom: 7px;
}

.section-heading {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 27px;
    font-weight: 700;
    color: white;
    margin-bottom: 6px;
}

.section-subtitle {
    color: #9299aa;
    font-size: 13px;
    margin-bottom: 20px;
}

.movie-card {
    background: linear-gradient(145deg, #171d2a, #101520);
    border: 1px solid rgba(255,255,255,0.075);
    border-radius: 16px;
    padding: 19px;
    min-height: 155px;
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

.info-panel {
    background: #111722;
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 17px;
    padding: 20px;
    margin-bottom: 15px;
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

div[data-testid="stMetricLabel"] {
    color: #9299aa;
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

.stTextInput input, .stSelectbox div[data-baseweb="select"] {
    background-color: #151b28;
    border-color: rgba(255,255,255,0.12);
    border-radius: 10px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
}

.stTabs [data-baseweb="tab"] {
    color: #aeb5c5;
}

hr {
    border-color: rgba(255,255,255,0.08);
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
# DATA LOADING
# ============================================================

@st.cache_data
def load_movies():
    possible_paths = [
        Path("movies.csv"),
        Path(__file__).resolve().parent / "movies.csv"
    ]

    csv_path = next(
        (path for path in possible_paths if path.exists()),
        None
    )

    if csv_path is None:
        return pd.DataFrame(columns=["title", "genre"])

    try:
        data = pd.read_csv(csv_path)
    except Exception:
        return pd.DataFrame(columns=["title", "genre"])

    data.columns = data.columns.str.strip().str.lower()

    if "title" not in data.columns or "genre" not in data.columns:
        return pd.DataFrame(columns=["title", "genre"])

    data = data[["title", "genre"]].copy()

    data["title"] = data["title"].fillna("").astype(str).str.strip()
    data["genre"] = data["genre"].fillna("Uncategorized").astype(str).str.strip()

    data = data[data["title"] != ""]
    data = data.drop_duplicates(subset=["title"], keep="first")
    data = data.reset_index(drop=True)

    return data


movies = load_movies()


# ============================================================
# SESSION STATE
# ============================================================

if "watchlist" not in st.session_state:
    st.session_state.watchlist = []

if "selected_movie" not in st.session_state:
    st.session_state.selected_movie = None


# ============================================================
# RECOMMENDATION ENGINE
# ============================================================

def tokenize(text):
    return set(re.findall(r"[a-z0-9]+", str(text).lower()))


def similarity(movie_a, movie_b):
    genre_a = tokenize(movie_a["genre"])
    genre_b = tokenize(movie_b["genre"])

    title_a = tokenize(movie_a["title"])
    title_b = tokenize(movie_b["title"])

    genre_score = (
        len(genre_a & genre_b) / len(genre_a | genre_b)
        if genre_a | genre_b else 0
    )

    title_score = (
        len(title_a & title_b) / len(title_a | title_b)
        if title_a | title_b else 0
    )

    return (genre_score * 0.75) + (title_score * 0.25)


def recommend_movies(selected_title, limit=6):
    selected = movies[movies["title"] == selected_title]

    if selected.empty:
        return pd.DataFrame()

    selected_movie = selected.iloc[0]

    results = movies[movies["title"] != selected_title].copy()

    if results.empty:
        return results

    results["similarity"] = results.apply(
        lambda row: similarity(selected_movie, row),
        axis=1
    )

    results = results.sort_values(
        by="similarity",
        ascending=False
    )

    return results.head(limit)


# ============================================================
# REUSABLE MOVIE CARD
# ============================================================

def movie_card(movie, index, show_add=True):
    title = str(movie["title"])
    genre = str(movie["genre"])

    safe_title = html.escape(title)
    safe_genre = html.escape(genre)

    st.markdown(
        f"""
        <div class="movie-card">
            <div class="movie-icon">🎬</div>
            <div class="movie-title">{safe_title}</div>
            <span class="movie-genre">{safe_genre}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    if show_add:
        if title in st.session_state.watchlist:
            if st.button(
                "✓ Saved",
                key=f"saved_{index}_{title}",
                use_container_width=True
            ):
                st.session_state.watchlist.remove(title)
                st.rerun()
        else:
            if st.button(
                "＋ Watchlist",
                key=f"add_{index}_{title}",
                use_container_width=True
            ):
                st.session_state.watchlist.append(title)
                st.rerun()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown(
        """
        <div style="padding:5px 0 25px;">
            <div style="font-size:34px;">🎬</div>
            <div style="font-size:24px;font-weight:800;color:white;">
                CINE<span style="color:#e9b44c;">MATCH</span>
            </div>
            <div style="font-size:10px;letter-spacing:3px;color:#8992a4;">
                AI MOVIE DISCOVERY
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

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

    st.metric(
        "Saved Movies",
        len(st.session_state.watchlist)
    )

    st.caption("Your personal movie discovery space.")


# ============================================================
# EMPTY DATASET HANDLING
# ============================================================

if movies.empty:
    st.error(
        "Movie dataset could not be loaded. "
        "Please ensure movies.csv is in the same repository folder as app.py "
        "and contains title and genre columns."
    )
    st.stop()


# ============================================================
# HOME PAGE
# ============================================================

if page == "🏠 Home":

    st.markdown(
        """
        <div class="hero">
            <div class="hero-tag">YOUR NEXT FAVORITE MOVIE STARTS HERE</div>
            <div class="hero-title">
                Discover Movies.<br>
                Find Your <span>Next Story.</span>
            </div>
            <div class="hero-desc">
                Explore movies, discover similar titles, and build your
                personal watchlist with CineMatch AI.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Movies", len(movies))

    with col2:
        st.metric("Genres", movies["genre"].nunique())

    with col3:
        st.metric("Watchlist", len(st.session_state.watchlist))

    with col4:
        st.metric("Discovery Engine", "Active")

    st.write("")

    st.markdown(
        """
        <div class="section-label">START EXPLORING</div>
        <div class="section-heading">Your Movie Universe</div>
        <div class="section-subtitle">
            A selection of movies from your collection.
        </div>
        """,
        unsafe_allow_html=True
    )

    sample = movies.head(6)

    cols = st.columns(3)

    for i, (_, movie) in enumerate(sample.iterrows()):
        with cols[i % 3]:
            movie_card(movie, f"home_{i}")

    st.divider()

    st.markdown(
        """
        <div class="feature-panel">
            <div style="font-size:24px;">✨ Smart Movie Discovery</div>
            <p style="color:#aeb5c5;">
                Choose a movie and let our recommendation engine
                find other titles with similar genres and title keywords.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# DISCOVER PAGE
# ============================================================

elif page == "🔎 Discover Movies":

    st.markdown(
        """
        <div class="section-label">EXPLORE THE COLLECTION</div>
        <div class="section-heading">Discover Movies</div>
        <div class="section-subtitle">
            Search your collection and filter by genre.
        </div>
        """,
        unsafe_allow_html=True
    )

    search_query = st.text_input(
        "Search movies",
        placeholder="Search by movie title..."
    )

    genres = sorted(movies["genre"].unique().tolist())

    selected_genre = st.selectbox(
        "Filter by genre",
        ["All Genres"] + genres
    )

    filtered = movies.copy()

    if search_query:
        filtered = filtered[
            filtered["title"].str.contains(
                search_query,
                case=False,
                na=False
            )
        ]

    if selected_genre != "All Genres":
        filtered = filtered[
            filtered["genre"] == selected_genre
        ]

    st.write(
        f"**{len(filtered)} movies found**"
    )

    if filtered.empty:
        st.info("No movies match your search. Try another title or genre.")
    else:
        cols = st.columns(3)

        for i, (_, movie) in enumerate(filtered.iterrows()):
            with cols[i % 3]:
                movie_card(movie, f"discover_{i}")


# ============================================================
# AI RECOMMENDATIONS PAGE
# ============================================================

elif page == "🤖 AI Recommendations":

    st.markdown(
        """
        <div class="section-label">INTELLIGENT DISCOVERY</div>
        <div class="section-heading">AI Movie Recommendations</div>
        <div class="section-subtitle">
            Select a movie to discover similar titles.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="feature-panel">
            <div style="font-size:20px;font-weight:700;color:#e9b44c;">
                ✨ How recommendations work
            </div>
            <p style="color:#aeb5c5;">
                CineMatch compares movie genres and title keywords
                to identify similar movies in your dataset.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    movie_titles = movies["title"].tolist()

    selected_movie = st.selectbox(
        "Choose a movie you like",
        movie_titles
    )

    if st.button(
        "✨ Generate Recommendations",
        use_container_width=True
    ):
        st.session_state.selected_movie = selected_movie

    if st.session_state.selected_movie:

        chosen = st.session_state.selected_movie

        st.divider()

        st.markdown(
            f"""
            <div class="section-label">BASED ON YOUR SELECTION</div>
            <div class="section-heading">
                Movies similar to {html.escape(chosen)}
            </div>
            """,
            unsafe_allow_html=True
        )

        recommendations = recommend_movies(chosen)

        if recommendations.empty:
            st.info("There are no other movies available to recommend.")
        else:
            cols = st.columns(3)

            for i, (_, movie) in enumerate(recommendations.iterrows()):
                with cols[i % 3]:
                    movie_card(movie, f"recommend_{i}")

                    st.caption(
                        f"Similarity score: {movie['similarity']:.0%}"
                    )


# ============================================================
# WATCHLIST PAGE
# ============================================================

elif page == "❤️ My Watchlist":

    st.markdown(
        """
        <div class="section-label">YOUR PERSONAL COLLECTION</div>
        <div class="section-heading">My Watchlist ❤️</div>
        <div class="section-subtitle">
            Keep track of the movies you want to watch.
        </div>
        """,
        unsafe_allow_html=True
    )

    if not st.session_state.watchlist:
        st.markdown(
            """
            <div class="feature-panel">
                <div style="font-size:38px;">🍿</div>
                <div style="font-size:21px;font-weight:700;">
                    Your watchlist is waiting.
                </div>
                <p style="color:#aeb5c5;">
                    Explore movies and press the Watchlist button
                    to save your favorites here.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    else:
        st.metric(
            "Movies saved",
            len(st.session_state.watchlist)
        )

        watchlist_movies = movies[
            movies["title"].isin(st.session_state.watchlist)
        ]

        cols = st.columns(3)

        for i, (_, movie) in enumerate(watchlist_movies.iterrows()):
            with cols[i % 3]:
                movie_card(movie, f"watchlist_{i}")

        if st.button("Clear Entire Watchlist"):
            st.session_state.watchlist = []
            st.rerun()


# ============================================================
# ANALYTICS PAGE
# ============================================================

elif page == "📊 Analytics":

    st.markdown(
        """
        <div class="section-label">DATA INSIGHTS</div>
        <div class="section-heading">Movie Analytics Dashboard</div>
        <div class="section-subtitle">
            Understand your movie collection through data.
        </div>
        """,
        unsafe_allow_html=True
    )

    genre_counts = (
        movies["genre"]
        .value_counts()
        .sort_values(ascending=False)
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Movies", len(movies))

    with col2:
        st.metric("Unique Genres", movies["genre"].nunique())

    with col3:
        st.metric(
            "Largest Genre",
            genre_counts.index[0] if not genre_counts.empty else "N/A"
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
                <div style="margin-bottom:16px;">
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

    st.dataframe(
        movies,
        use_container_width=True,
        hide_index=True
    )

    csv_data = movies.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇ Download Movie Dataset",
        data=csv_data,
        file_name="cinematch_movies.csv",
        mime="text/csv"
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        🎬 CINEMATCH AI · DISCOVER YOUR NEXT FAVORITE STORY
        <br><br>
        Built with Python and Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
