
# ============================================================
# CINEMATCH AI
# SCALABLE MOVIE RECOMMENDATION ENGINE
# Version 3.0
# Supports MovieLens datasets
# ============================================================

import re
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class MovieRecommender:

    def __init__(self, csv_path="movies.csv"):

        self.csv_path = Path(csv_path)
        self.movies = pd.DataFrame()
        self.tfidf_matrix = None
        self.vectorizer = None

        self.load_data()

    # --------------------------------------------------------
    # LOAD DATASET
    # --------------------------------------------------------

    def load_data(self):

        if not self.csv_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {self.csv_path}"
            )

        self.movies = pd.read_csv(self.csv_path)

        self.movies.columns = (
            self.movies.columns.str.strip().str.lower()
        )

        if "title" not in self.movies.columns:
            raise ValueError(
                "Dataset must contain a title column."
            )

        # Support both the original dataset and MovieLens.
        if "genre" not in self.movies.columns:

            if "genres" in self.movies.columns:
                self.movies.rename(
                    columns={"genres": "genre"},
                    inplace=True
                )
            else:
                self.movies["genre"] = "Unknown"

        self.movies["title"] = (
            self.movies["title"]
            .fillna("")
            .astype(str)
            .str.strip()
        )

        self.movies["genre"] = (
            self.movies["genre"]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

        self.movies = self.movies[
            self.movies["title"] != ""
        ].copy()

        self.movies.drop_duplicates(
            subset=["title"],
            keep="first",
            inplace=True
        )

        self.movies.reset_index(
            drop=True,
            inplace=True
        )

        self.build_model()

    # --------------------------------------------------------
    # TEXT CLEANING
    # --------------------------------------------------------

    @staticmethod
    def clean_text(text):

        text = str(text).lower()

        text = re.sub(
            r"[^a-z0-9\s]",
            " ",
            text
        )

        text = re.sub(
            r"\s+",
            " ",
            text
        )

        return text.strip()

    # --------------------------------------------------------
    # BUILD TF-IDF MODEL
    # --------------------------------------------------------

    def build_model(self):

        if self.movies.empty:
            self.tfidf_matrix = None
            return

        self.movies["combined_features"] = (
            self.movies["title"].apply(self.clean_text)
            + " "
            + self.movies["genre"].apply(self.clean_text)
        )

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000
        )

        # Keep the matrix sparse to reduce memory usage.
        self.tfidf_matrix = self.vectorizer.fit_transform(
            self.movies["combined_features"]
        )

    # --------------------------------------------------------
    # RECOMMEND MOVIES
    # --------------------------------------------------------

    def recommend(self, movie_title, limit=6):

        if self.movies.empty or self.tfidf_matrix is None:
            return pd.DataFrame()

        matches = self.movies[
            self.movies["title"].str.lower()
            == str(movie_title).strip().lower()
        ]

        if matches.empty:
            return pd.DataFrame()

        movie_index = matches.index[0]

        # Compare only the selected movie with the collection.
        scores = cosine_similarity(
            self.tfidf_matrix[movie_index],
            self.tfidf_matrix
        ).flatten()

        results = self.movies.copy()

        results["similarity"] = scores

        results = results[
            results.index != movie_index
        ]

        results = results.sort_values(
            "similarity",
            ascending=False
        )

        return results[
            ["title", "genre", "similarity"]
        ].head(limit).reset_index(drop=True)

    # --------------------------------------------------------
    # SEARCH MOVIES
    # --------------------------------------------------------

    def search_movies(self, query):

        if self.movies.empty:
            return pd.DataFrame()

        query = str(query).strip()

        if not query:
            return self.movies[
                ["title", "genre"]
            ].copy()

        results = self.movies[
            self.movies["title"].str.contains(
                query,
                case=False,
                na=False,
                regex=False
            )
            |
            self.movies["genre"].str.contains(
                query,
                case=False,
                na=False,
                regex=False
            )
        ]

        return results[
            ["title", "genre"]
        ].reset_index(drop=True)

    # --------------------------------------------------------
    # AVAILABLE GENRES
    # --------------------------------------------------------

    def get_genres(self):

        if self.movies.empty:
            return []

        genres = set()

        for value in self.movies["genre"].dropna():

            for genre in str(value).split("|"):

                genre = genre.strip()

                if genre and genre.lower() != "(no genres listed)":
                    genres.add(genre)

        return sorted(genres)

    # --------------------------------------------------------
    # FILTER BY GENRE
    # --------------------------------------------------------

    def get_by_genre(self, genre):

        if self.movies.empty:
            return pd.DataFrame()

        if str(genre).lower() == "all genres":
            return self.movies[
                ["title", "genre"]
            ].copy()

        results = self.movies[
            self.movies["genre"].apply(
                lambda value: str(genre).lower()
                in [
                    item.strip().lower()
                    for item in str(value).split("|")
                ]
            )
        ]

        return results[
            ["title", "genre"]
        ].reset_index(drop=True)

    # --------------------------------------------------------
    # DATASET STATISTICS
    # --------------------------------------------------------

    def get_statistics(self):

        if self.movies.empty:

            return {
                "total_movies": 0,
                "total_genres": 0,
                "genre_distribution": {}
            }

        distribution = {}

        for genre in self.get_genres():

            count = self.movies["genre"].apply(
                lambda value: genre.lower()
                in [
                    item.strip().lower()
                    for item in str(value).split("|")
                ]
            ).sum()

            distribution[genre] = int(count)

        distribution = dict(
            sorted(
                distribution.items(),
                key=lambda item: item[1],
                reverse=True
            )
        )

        return {
            "total_movies": len(self.movies),
            "total_genres": len(self.get_genres()),
            "genre_distribution": distribution
        }


# ============================================================
# STANDALONE TEST
# ============================================================

if __name__ == "__main__":

    recommender = MovieRecommender()

    stats = recommender.get_statistics()

    print("\n🎬 CINEMATCH AI")
    print("=" * 45)

    print("Total Movies:", stats["total_movies"])
    print("Total Genres:", stats["total_genres"])

    print("\nAvailable Genres:")

    for genre in recommender.get_genres():
        print("-", genre)

    if not recommender.movies.empty:

        selected = recommender.movies.iloc[0]["title"]

        print(f"\nRecommendations for: {selected}")

        recommendations = recommender.recommend(
            selected,
            limit=10
        )

        print(
            recommendations.to_string(index=False)
        )
