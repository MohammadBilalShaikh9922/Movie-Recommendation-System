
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
        self.similarity_matrix = None

        self.load_data()

    def load_data(self):

        if not self.csv_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {self.csv_path}"
            )

        data = pd.read_csv(self.csv_path)

        data.columns = (
            data.columns.str.strip().str.lower()
        )

        if "title" not in data.columns:
            raise ValueError(
                "Dataset must contain a title column."
            )

        # Support both the old and new dataset formats.
        if "genre" in data.columns:
            genre_column = "genre"
        elif "genres" in data.columns:
            genre_column = "genres"
        else:
            genre_column = None

        self.movies = pd.DataFrame()

        self.movies["title"] = (
            data["title"]
            .fillna("")
            .astype(str)
            .str.strip()
        )

        if genre_column:
            self.movies["genre"] = (
                data[genre_column]
                .fillna("Unknown")
                .astype(str)
                .str.replace("|", ", ", regex=False)
                .str.strip()
            )
        else:
            self.movies["genre"] = "Unknown"

        self.movies = self.movies[
            self.movies["title"] != ""
        ]

        self.movies = self.movies.drop_duplicates(
            subset=["title"],
            keep="first"
        ).reset_index(drop=True)

        self.build_model()

    @staticmethod
    def clean_text(text):

        text = str(text).lower()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    def build_model(self):

        if self.movies.empty:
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

        self.tfidf_matrix = (
            self.vectorizer.fit_transform(
                self.movies["combined_features"]
            )
        )

        self.similarity_matrix = cosine_similarity(
            self.tfidf_matrix,
            self.tfidf_matrix
        )

    def recommend(self, movie_title, limit=6):

        if self.movies.empty:
            return pd.DataFrame()

        matches = self.movies[
            self.movies["title"].str.lower()
            == str(movie_title).strip().lower()
        ]

        if matches.empty:
            return pd.DataFrame()

        movie_index = matches.index[0]

        scores = list(
            enumerate(
                self.similarity_matrix[movie_index]
            )
        )

        scores = sorted(
            scores,
            key=lambda item: item[1],
            reverse=True
        )

        results = []

        for index, score in scores:

            if index == movie_index:
                continue

            movie = self.movies.iloc[index]

            results.append({
                "title": movie["title"],
                "genre": movie["genre"],
                "similarity": round(float(score), 4)
            })

            if len(results) >= limit:
                break

        return pd.DataFrame(results)

    def search_movies(self, query):

        if self.movies.empty:
            return self.movies[["title", "genre"]].copy()

        query = str(query).strip()

        if not query:
            return self.movies[
                ["title", "genre"]
            ].copy()

        results = self.movies[
            self.movies["title"].str.contains(
                query,
                case=False,
                na=False
            )
            |
            self.movies["genre"].str.contains(
                query,
                case=False,
                na=False
            )
        ]

        return results[
            ["title", "genre"]
        ].reset_index(drop=True)

    def get_by_genre(self, genre):

        if str(genre).lower() == "all genres":
            return self.movies[
                ["title", "genre"]
            ].copy()

        results = self.movies[
            self.movies["genre"].str.lower()
            == str(genre).lower()
        ]

        return results[
            ["title", "genre"]
        ].reset_index(drop=True)

    def get_genres(self):

        if self.movies.empty:
            return []

        return sorted(
            self.movies["genre"]
            .dropna()
            .unique()
            .tolist()
        )

    def get_statistics(self):

        if self.movies.empty:
            return {
                "total_movies": 0,
                "total_genres": 0,
                "genre_distribution": {}
            }

        distribution = {}

        # A movie may belong to multiple genres.
        for genres in self.movies["genre"]:
            for genre in str(genres).split(","):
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

    print("\nCINEMATCH AI")
    print("=" * 40)

    stats = recommender.get_statistics()

    print("Total Movies:", stats["total_movies"])
    print("Total Genres:", stats["total_genres"])

    if not recommender.movies.empty:

        selected = recommender.movies.iloc[0]["title"]

        print("\nRecommendations for:", selected)

        print(
            recommender.recommend(selected).to_string(
                index=False
            )
        )
