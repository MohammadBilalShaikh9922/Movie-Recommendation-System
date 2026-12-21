
# 🎬 CineMatch AI — Intelligent Movie Discovery Platform

<p align="center">
  <strong>Discover movies. Explore stories. Find your next favorite.</strong>
</p>

<p align="center">
  <a href="https://cinematch-ai-platform.streamlit.app/">
    <img src="https://img.shields.io/badge/Live%20Demo-Launch%20CineMatch%20AI-ff4b4b?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Demo">
  </a>
  <a href="https://github.com/MohammadBilalShaikh9922/Movie-Recommendation-System">
    <img src="https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github" alt="GitHub">
  </a>
</p>

---

## 🚀 Overview

**CineMatch AI** is an intelligent movie discovery and recommendation platform built with Python, Streamlit, and Machine Learning.

It helps users discover movies based on their interests using a content-based recommendation engine powered by **TF-IDF vectorization and cosine similarity**.

With an extensive dataset of over 9,700 movies, TMDB-powered movie posters and ratings, interactive filters, personalized watchlists, and analytics, CineMatch AI provides an engaging movie exploration experience.

🔗 **Live Application:**  
https://cinematch-ai-platform.streamlit.app/

---

## ✨ Features

### 🧠 AI-Powered Movie Recommendations
- Content-based movie recommendation system.
- TF-IDF vectorization for movie feature extraction.
- Cosine similarity to identify movies with similar characteristics.
- Similarity scores for recommended movies.
- Searchable movie selection.

### 🔎 Intelligent Movie Discovery
- Explore a database of 9,700+ movies.
- Search movies by title or keyword.
- Filter movies by genre.
- Filter by individual release year.
- Filter using custom year ranges.
- Sort by title, newest, or oldest.
- Pagination for easier browsing.
- Reset all filters with one click.

### 🎞️ TMDB Movie Integration
- Movie posters.
- Movie ratings.
- Release dates.
- Movie runtime.
- Genre information.
- Story synopsis and overview.
- Cast information.
- Director details.
- Interactive movie details popup.

### ❤️ Personal Watchlist
- Add movies to your watchlist.
- Remove saved movies.
- View saved movies in one place.
- Clear the entire watchlist.

### 📊 Movie Analytics
- Genre distribution.
- Release-year trends.
- Dataset exploration.
- Dataset preview.
- CSV data download.

### 🎨 Modern User Interface
- Cinematic dark-themed design.
- Responsive movie cards.
- Organized navigation.
- Interactive sections.
- Streamlit-powered interface.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend / UI | Streamlit |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Recommendation Algorithm | TF-IDF, Cosine Similarity |
| Movie Metadata | TMDB API |
| HTTP Requests | Requests |
| Data Visualization | Streamlit Charts |
| Deployment | Streamlit Community Cloud |
| Version Control | Git & GitHub |

---

## 🧠 How the Recommendation Engine Works

CineMatch AI uses a content-based filtering approach.

The recommendation process follows these steps:

**1. Movie Feature Preparation**

Movie information, including genres and available descriptive features, is prepared for analysis.

**2. Text Vectorization**

TF-IDF (Term Frequency–Inverse Document Frequency) converts textual movie features into numerical vectors.

**3. Similarity Calculation**

Cosine similarity measures how closely movie feature vectors relate to each other.

**4. Recommendation Generation**

When a user selects a movie, the engine identifies and ranks similar movies based on their similarity scores.

**5. Results Display**

The platform presents recommended movies with their posters, ratings, and relevant details.

---

## 📂 Project Structure

```text
Movie-Recommendation-System/
│
├── app.py
│
├── movie_recommender.py
│
├── tmdb_client.py
│
├── tmdb_ui.py
│
├── movies.csv
│
├── requirements.txt
│
├── README.md
│
└── .streamlit/
    └── secrets.toml
```

*Note: `secrets.toml` should remain private and must not be committed to GitHub.*

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/MohammadBilalShaikh9922/Movie-Recommendation-System.git
```

### 2. Navigate to the Project Directory

```bash
cd Movie-Recommendation-System
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure TMDB API

Create a `.streamlit/secrets.toml` file and add your TMDB API key:

```toml
TMDB_API_KEY = "YOUR_TMDB_API_KEY"
```

Get an API key from:

https://www.themoviedb.org/

Keep your API key private.

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

---

## 📊 Dataset

CineMatch AI uses the **MovieLens Latest Small Dataset**.

- Source: GroupLens Research
- Dataset: MovieLens Latest Small
- Movies: Approximately 9,700+
- Information: Movie titles and genres

Dataset source:

https://grouplens.org/datasets/movielens/latest/

---

## 🌐 External API

### The Movie Database (TMDB)

CineMatch AI uses the TMDB API to retrieve movie metadata, including:

- Movie posters
- Ratings
- Release information
- Runtime
- Overview
- Cast and crew

TMDB website:

https://www.themoviedb.org/

This product uses the TMDB API but is not endorsed or certified by TMDB.

---

## 🚀 Live Demo

Experience CineMatch AI:

### 👉 https://cinematch-ai-platform.streamlit.app/

Explore movies, discover similar titles, and build your personal watchlist.

---

## 🔮 Future Improvements

Potential future enhancements include:

- User authentication and persistent watchlists.
- Personalized recommendation profiles.
- Collaborative filtering.
- Advanced movie search.
- Mood-based movie recommendations.
- Multi-language movie discovery.
- More detailed recommendation explanations.

---

## 👨‍💻 Developer

**Mohammad Bilal Shaikh**

B.E. Computer Engineering Student  
Marathwada Mitramandal Institute of Technology, Pune

- GitHub: [MohammadBilalShaikh9922](https://github.com/MohammadBilalShaikh9922)
- LinkedIn: [Mohammad Bilal Shaikh](https://www.linkedin.com/in/mohammad-bilal-shaikh-2a73b3327/)
- Email: bilalshaikh1339@gmail.com

---

## 📜 License

This project is developed for educational and portfolio purposes.

Movie metadata and images are provided through TMDB and are subject to their respective terms and policies.

---

<p align="center">
  <strong>🎬 CineMatch AI</strong>
  <br>
  Discover. Recommend. Enjoy.
  <br><br>
  Made with ❤️ by Mohammad Bilal Shaikh
</p>
