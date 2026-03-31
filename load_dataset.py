import pandas as pd
import ast
import os
from dotenv import load_dotenv
import weaviate

load_dotenv()

DATASET_PATH = "datasets"


def check_env_vars():
    missing = [name for name in ["WEAVIATE_URL", "WEAVIATE_API_KEY", "OPENAI_API_KEY"] if not os.getenv(name)]
    if missing:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing)}. "
            "Please set them in .env or environment."
        )


def connect_weaviate():
    check_env_vars()
    return weaviate.connect_to_weaviate_cloud(
        cluster_url=os.getenv("WEAVIATE_URL"),
        auth_credentials=weaviate.auth.AuthApiKey(os.getenv("WEAVIATE_API_KEY")),
        headers={
            "X-OpenAI-Api-Key": os.getenv("OPENAI_API_KEY")
        }
    )


def ensure_dataset_files():
    movie_path = os.path.join(DATASET_PATH, "movies.csv")
    actor_path = os.path.join(DATASET_PATH, "fixed_movies.csv")

    missing = [p for p in [movie_path, actor_path] if not os.path.exists(p)]
    if missing:
        raise FileNotFoundError(
            f"Required dataset files not found: {', '.join(missing)}. "
            "Put movies.csv and fixed_movies.csv in the datasets/ folder."
        )


def load_movies_df():
    df = pd.read_csv(os.path.join(DATASET_PATH, "movies.csv"))
    df.columns = df.columns.str.strip().str.lower()

    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df = df.dropna(subset=["title"])

    df["title"] = df["title"].astype(str).str.strip()
    df["description"] = df["description"].astype(str).fillna("")
    df["genre"] = df["genre"].astype(str).str.strip()

    return df


def load_actors_df():
    df = pd.read_csv(os.path.join(DATASET_PATH, "fixed_movies.csv"))
    df.columns = df.columns.str.strip().str.lower()

    df["age"] = pd.to_numeric(df["age"], errors="coerce")

    def parse_movies(x):
        if isinstance(x, str):
            try:
                return ast.literal_eval(x)
            except:
                return [x]
        return x

    df["movies"] = df["movies"].apply(parse_movies)
    df["name"] = df["name"].astype(str).str.strip()

    return df


def recreate_collections(client):
    if "Movies" in client.collections.list_all():
        client.collections.delete("Movies")

    if "Actors" in client.collections.list_all():
        client.collections.delete("Actors")

    client.collections.create(
        name="Movies",
        properties=[
            {"name": "title", "data_type": "text"},
            {"name": "description", "data_type": "text"},
            {"name": "genre", "data_type": "text"},
            {"name": "rating", "data_type": "number"},
        ],
        vectorizer_config=weaviate.classes.config.Configure.Vectorizer.text2vec_openai()
    )

    client.collections.create(
        name="Actors",
        properties=[
            {"name": "name", "data_type": "text"},
            {"name": "age", "data_type": "number"},
            {"name": "movies", "data_type": "text[]"},
        ],
        vectorizer_config=weaviate.classes.config.Configure.Vectorizer.text2vec_openai()
    )


def insert_data(client, movies_df, actors_df):
    movies = client.collections.get("Movies")
    actors = client.collections.get("Actors")

    with movies.batch.dynamic() as batch:
        for _, row in movies_df.iterrows():
            batch.add_object({
                "title": row["title"],
                "description": row["description"],
                "genre": row["genre"],
                "rating": float(row["rating"]) if not pd.isna(row["rating"]) else None
            })

    with actors.batch.dynamic() as batch:
        for _, row in actors_df.iterrows():
            batch.add_object({
                "name": row["name"],
                "age": int(row["age"]) if not pd.isna(row["age"]) else None,
                "movies": row["movies"]
            })


def load_dataset():
    print("📦 Loading CSVs...")

    ensure_dataset_files()

    movies_df = load_movies_df()
    actors_df = load_actors_df()

    client = connect_weaviate()

    print("🧹 Recreating collections...")
    recreate_collections(client)

    print("⬆️ Inserting data...")
    insert_data(client, movies_df, actors_df)

    print("✅ Done!")


if __name__ == "__main__":
    load_dataset()