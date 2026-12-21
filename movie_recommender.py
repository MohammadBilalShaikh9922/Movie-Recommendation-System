
# ============================================================
# CINEMATCH AI
# MACHINE LEARNING MOVIE RECOMMENDATION ENGINE
# Version 2.0
# ============================================================

import re
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class MovieRecommender:
    """
    Content-based movie recommendation engine.

    Uses TF-IDF and cosine similarity to identify
    movies with similar textual characteristics.
    """

    def __init__(self, csv_path="movies.csv"):
        self.csv_path = Path(csv_path)
        self.movies = pd.DataFrame()
        self.tfidf_matrix = None
        self.similarity_matrix = None
        self.vectorizer = None

        self.load_data()

    # --------------------------------------------------------
    # LOAD DATA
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
                "Dataset must contain a 'title' column."
            )

        if "genre" not in self.movies.columns:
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
    # TEXT PREPROCESSING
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
            self.similarity_matrix = None
            return

        self.movies["combined_features"] = (
            self.movies["title"].apply(self.clean_text)
            + " "
            + self.movies["genre"].apply(self.clean_text)
        )

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=5000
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

    # --------------------------------------------------------
    # RECOMMEND MOVIES
    # --------------------------------------------------------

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

        recommendations = []

        for index, score in scores:

            # Exclude the selected movie itself.
            if index == movie_index:
                continue

            movie = self.movies.iloc[index]

            recommendations.append({
                "title": movie["title"],
                "genre": movie["genre"],
                "similarity": round(float(score), 4)
            })

            if len(recommendations) >= limit:
                break

        return pd.DataFrame(recommendations)

    # --------------------------------------------------------
    # SEARCH MOVIES
    # --------------------------------------------------------

    def search_movies(self, query):

        if self.movies.empty:
            return self.movies.copy()

        query = str(query).strip()

        if not query:
            return self.movies.copy()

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
            self.movies["genre"].str.lower()
            == str(genre).lower()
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

        return sorted(
            self.movies["genre"].dropna().unique().tolist()
        )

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

        distribution = (
            self.movies["genre"]
            .value_counts()
            .to_dict()
        )

        return {
            "total_movies": len(self.movies),
            "total_genres": self.movies["genre"].nunique(),
            "genre_distribution": distribution
        }


# ============================================================
# STANDALONE TEST
# ============================================================

if __name__ == "__main__":

    recommender = MovieRecommender()

    print("\n🎬 CINEMATCH AI")
    print("=" * 45)

    statistics = recommender.get_statistics()

    print("Total Movies:", statistics["total_movies"])
    print("Total Genres:", statistics["total_genres"])

    print("\nAvailable Genres:")

    for genre in recommender.get_genres():
        print("-", genre)

    movie_list = recommender.movies["title"].tolist()

    if movie_list:

        selected = movie_list[0]

        print(f"\nRecommendations for: {selected}")

        results = recommender.recommend(selected)

        if results.empty:
            print("No recommendations found.")
        else:
            print(
                results.to_string(index=False)
            )
