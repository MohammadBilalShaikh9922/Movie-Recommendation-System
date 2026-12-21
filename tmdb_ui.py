
import html

import streamlit as st

from tmdb_client import (
    get_full_movie_details,
    get_poster_url,
    get_api_key,
    search_movie,
)


def render_movie_poster(title):
    """Display a consistently sized, centered TMDB poster and rating."""

    movie = None

    if get_api_key():
        movie = search_movie(title)

    poster_url = None
    rating_text = "Rating unavailable"

    if movie:
        poster_url = get_poster_url(movie.get("poster_path"))

        rating = movie.get("vote_average")

        if rating is not None:
            try:
                rating_text = f"⭐ TMDB Rating: {float(rating):.1f}/10"
            except (ValueError, TypeError):
                pass

    if poster_url:
        safe_url = html.escape(poster_url, quote=True)

        poster_html = f"""
        <div style="
            width:100%;
            height:280px;
            display:flex;
            justify-content:center;
            align-items:center;
            overflow:hidden;
        ">
            <img
                src="{safe_url}"
                alt="Movie poster"
                style="
                    width:180px;
                    max-width:100%;
                    height:270px;
                    object-fit:cover;
                    display:block;
                    border-radius:12px;
                    box-shadow:0 8px 22px rgba(0,0,0,0.35);
                "
            />
        </div>
        """
    else:
        poster_html = """
        <div style="
            width:100%;
            height:280px;
            display:flex;
            justify-content:center;
            align-items:center;
        ">
            <div style="
                width:180px;
                max-width:100%;
                height:270px;
                display:flex;
                align-items:center;
                justify-content:center;
                background:linear-gradient(145deg,#202a3a,#111722);
                border:1px solid rgba(255,255,255,0.08);
                border-radius:12px;
                font-size:48px;
            ">🎬</div>
        </div>
        """

    st.markdown(
        poster_html,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div style="
            min-height:30px;
            display:flex;
            align-items:center;
            justify-content:center;
            text-align:center;
            font-size:12px;
            color:#d6b86a;
            margin-top:2px;
            margin-bottom:8px;
        ">
            {html.escape(rating_text)}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_movie_details(title):
    """Display detailed TMDB information for a selected movie."""

    if not get_api_key():
        st.warning(
            "TMDB API key not found. Please check Streamlit Cloud Secrets."
        )
        return

    with st.spinner("Loading movie information from TMDB..."):
        details = get_full_movie_details(title)

    if not details:
        st.info(
            "Additional movie information is not available for this title."
        )
        return

    st.markdown("### 🎬 Movie Details")

    poster_url = get_poster_url(details.get("poster_path"))

    left, right = st.columns([1, 2])

    with left:
        if poster_url:
            st.image(
                poster_url,
                use_container_width=True
            )
        else:
            st.markdown("### 🎞️")
            st.caption("Poster unavailable")

    with right:
        st.markdown(f"## {details.get('title') or title}")

        tagline = details.get("tagline")

        if tagline:
            st.caption(tagline)

        rating = details.get("vote_average")

        if rating is not None:
            st.metric("⭐ TMDB Rating", f"{float(rating):.1f}/10")

        release_date = details.get("release_date") or "Unavailable"
        runtime = details.get("runtime")

        info_col1, info_col2 = st.columns(2)

        info_col1.markdown("**Release Date**")
        info_col1.write(release_date)

        info_col2.markdown("**Runtime**")
        info_col2.write(
            f"{runtime} minutes" if runtime else "Unavailable"
        )

        genres = [
            genre.get("name", "")
            for genre in details.get("genres", [])
            if genre.get("name")
        ]

        st.markdown("**Genres**")
        st.write(" · ".join(genres) if genres else "Unavailable")

        st.markdown("**Overview**")
        overview = details.get("overview")

        st.write(
            overview
            if overview
            else "No synopsis is available for this movie."
        )

    st.caption(
        "Movie information and images provided by TMDB. "
        "This product uses the TMDB API but is not endorsed or certified by TMDB."
    )
