
import streamlit as st

from tmdb_client import (
    get_full_movie_details,
    get_poster_url,
    get_api_key,
    search_movie,
)


def render_movie_poster(title):
    """Display a cached TMDB poster and rating for a movie card."""

    movie = None

    if get_api_key():
        movie = search_movie(title)

    if movie:
        poster_url = get_poster_url(movie.get("poster_path"))
        rating = movie.get("vote_average")

        if poster_url:
            st.image(
                poster_url,
                use_container_width=True
            )
        else:
            st.markdown(
                """
                <div style="
                    height:220px;
                    display:flex;
                    align-items:center;
                    justify-content:center;
                    background:linear-gradient(145deg,#202a3a,#111722);
                    border-radius:12px;
                    font-size:48px;
                ">🎬</div>
                """,
                unsafe_allow_html=True
            )

        if rating is not None:
            try:
                st.caption(f"⭐ TMDB Rating: {float(rating):.1f}/10")
            except (ValueError, TypeError):
                st.caption("⭐ Rating unavailable")
        else:
            st.caption("⭐ Rating unavailable")

    else:
        st.markdown(
            """
            <div style="
                height:220px;
                display:flex;
                align-items:center;
                justify-content:center;
                background:linear-gradient(145deg,#202a3a,#111722);
                border-radius:12px;
                font-size:48px;
            ">🎬</div>
            """,
            unsafe_allow_html=True
        )
        st.caption("Movie poster unavailable")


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
            st.image(poster_url, use_container_width=True)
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
