import pandas as pd
import requests
from sqlalchemy import create_engine

# ================= CONFIG =================
OMDB_API_KEY = "YOUR_OMDB_API_KEY_HERE" # put your key
DB_NAME = "movies.db"
MAX_API_CALLS = 100
# =========================================

engine = create_engine(f"sqlite:///{DB_NAME}")

# ================= EXTRACT =================
print("Reading CSV files...")

movies = pd.read_csv("data/movies.csv")
ratings = pd.read_csv("data/ratings.csv")

# Extract release year
movies["release_year"] = movies["title"].str.extract(r"\((\d{4})\)")

# ================= GENRE NORMALIZATION =================
movies["genres_list"] = movies["genres"].str.split("|")

all_genres = set(g for sub in movies["genres_list"] for g in sub)

genres_df = pd.DataFrame(
    [{"genre_id": i + 1, "genre_name": g} for i, g in enumerate(sorted(all_genres))]
)

genre_map = dict(zip(genres_df["genre_name"], genres_df["genre_id"]))

movie_genres_rows = []
for _, row in movies.iterrows():
    for g in row["genres_list"]:
        movie_genres_rows.append({
            "movie_id": row["movieId"],
            "genre_id": genre_map[g]
        })

movie_genres_df = pd.DataFrame(movie_genres_rows)

# ================= OMDb API =================
def fetch_omdb(title):
    try:
        url = f"http://www.omdbapi.com/?t={title}&apikey={OMDB_API_KEY}"
        res = requests.get(url, timeout=5).json()

        if res.get("Response") == "True":
            imdb_rating = res.get("imdbRating")
            imdb_rating = float(imdb_rating) if imdb_rating not in ["N/A", None] else None

            return res.get("Director"), res.get("Plot"), imdb_rating
    except Exception:
        pass

    return None, None, None

# ================= TRANSFORM =================
print(f"Fetching OMDb data for first {MAX_API_CALLS} movies...")

movies["director"] = None
movies["plot"] = None
movies["imdb_rating"] = None

subset = movies.head(MAX_API_CALLS).copy()

subset[["director", "plot", "imdb_rating"]] = subset["title"].apply(
    lambda x: pd.Series(fetch_omdb(x))
)

movies.update(subset)

movies = movies.dropna(subset=["release_year"])
movies["release_year"] = movies["release_year"].astype(int)

# ================= LOAD =================
print("Loading data into SQLite database...")

movies_final = movies.rename(columns={"movieId": "movie_id"})[
    ["movie_id", "title", "release_year", "director", "plot", "imdb_rating"]
]

ratings_final = ratings.rename(columns={"movieId": "movie_id"})

movies_final.to_sql("movies", engine, if_exists="replace", index=False)
ratings_final.to_sql("ratings", engine, if_exists="replace", index=False)
genres_df.to_sql("genres", engine, if_exists="replace", index=False)
movie_genres_df.to_sql("movie_genres", engine, if_exists="replace", index=False)

print("✅ ETL Pipeline Completed Successfully")
print(f"📁 Database created: {DB_NAME}")
