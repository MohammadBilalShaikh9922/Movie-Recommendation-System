
# ============================================================
# CINEMATCH AI — MOVIE RECOMMENDATION ENGINE
# Supports MovieLens datasets and custom movie CSV files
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
        self.vectorizer = None
        self.tfidf_matrix = None
        self.load_data()

    def load_data(self):

        if not self.csv_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {self.csv_path}"
            )

        data = pd.read_csv(self.csv_path)

        data.columns = data.columns.str.strip().str.lower()

        if "title" not in data.columns:
            raise ValueError("Missing title column.")

        genre_column = (
            "genre" if "genre" in data.columns
            else "genres" if "genres" in data.columns
            else None
        )

        self.movies = pd.DataFrame()

        self.movies["title"] = (
            data["title"].fillna("").astype(str).str.strip()
        )

        self.movies["genre"] = (
            data[genre_column]
            .fillna("Unknown")
            .astype(str)
            .str.replace("|", ", ", regex=False)
            if genre_column
            else "Unknown"
        )

        self.movies = self.movies[
            self.movies["title"] != ""
        ].drop_duplicates(
            subset=["title"]
        ).reset_index(drop=True)

        self.build_model()

    @staticmethod
    def clean_text(text):

        text = str(text).lower()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        return re.sub(r"\s+", " ", text).strip()

    def build_model(self):

        if self.movies.empty:
            return

        features = (
            self.movies["title"].apply(self.clean_text)
            + " "
            + self.movies["genre"].apply(self.clean_text)
        )

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000,
            dtype="float32"
        )

        self.tfidf_matrix = self.vectorizer.fit_transform(
            features
        )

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

        selected_vector = self.tfidf_matrix[movie_index]

        scores = cosine_similarity(
            selected_vector,
            self.tfidf_matrix
        ).flatten()

        ranked_indices = scores.argsort()[::-1]

        results = []

        for index in ranked_indices:

            if index == movie_index:
                continue

            movie = self.movies.iloc[index]

            results.append({
                "title": movie["title"],
                "genre": movie["genre"],
                "similarity": round(float(scores[index]), 4)
            })

            if len(results) >= limit:
                break

        return pd.DataFrame(results)

    def search_movies(self, query):

        if not query or not str(query).strip():
            return self.movies[["title", "genre"]].copy()

        query = str(query).strip()

        results = self.movies[
            self.movies["title"].str.contains(
                query, case=False, na=False
            )
            |
            self.movies["genre"].str.contains(
                query, case=False, na=False
            )
        ]

        return results[["title", "genre"]].reset_index(drop=True)

    def get_by_genre(self, genre):

        if str(genre).lower() == "all genres":
            return self.movies[["title", "genre"]].copy()

        results = self.movies[
            self.movies["genre"].str.lower()
            == str(genre).lower()
        ]

        return results[["title", "genre"]].reset_index(drop=True)

    def get_genres(self):

        genres = set()

        for value in self.movies["genre"].dropna():
            for genre in str(value).split(","):
                genre = genre.strip()

                if genre and genre != "Unknown":
                    genres.add(genre)

        return sorted(genres)

    def get_statistics(self):

        distribution = {}

        for value in self.movies["genre"]:
            for genre in str(value).split(","):
                genre = genre.strip()

                if genre and genre != "Unknown":
                    distribution[genre] = (
                        distribution.get(genre, 0) + 1
                    )

        return {
            "total_movies": len(self.movies),
            "total_genres": len(distribution),
            "genre_distribution": distribution
        }


if __name__ == "__main__":

    recommender = MovieRecommender()

    print("CINEMATCH AI")
    print("=" * 40)

    stats = recommender.get_statistics()

    print("Total Movies:", stats["total_movies"])
    print("Total Genres:", stats["total_genres"])

    if not recommender.movies.empty:
        selected = recommender.movies.iloc[0]["title"]

        print("\nRecommendations for:", selected)
        print(recommender.recommend(selected).to_string(index=False))
