import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

from recommender import Recommender


# =======================
# Initialization
# =======================

load_dotenv()

_api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=_api_key) if _api_key else None

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR.parent / "data" / "Netflix_titles.csv"

_recommender = None
_load_error = None

if CSV_PATH.exists():
    try:
        _recommender = Recommender(str(CSV_PATH))
    except Exception as e:  # pragma: no cover
        _load_error = str(e)
else:
    _load_error = f"Dataset not found: {CSV_PATH}"


# =======================
# Public API
# =======================

def dataset_ready():
    return _recommender is not None


def dataset_error():
    return _load_error


def get_raw_recommendations(liked: str, n: int = 10):
    if _recommender is None:
        return None
    return _recommender.get_candidates(liked, n=n)


def recommend_movie(liked: str, candidates) -> str:
    """Ask Gemini to pick and justify the best matches from candidates."""

    if candidates is None or candidates.empty:
        return "I couldn't find that title in the catalog yet."

    if client is None:
        return (
            "Recommendations are unavailable right now (no GEMINI_API_KEY "
            "configured), but the data-driven matches below are still live."
        )

    titles = "\n".join(f"- {t}" for t in candidates["title"].tolist())

    prompt = f"""
A user liked: {liked}

The recommendation engine found these candidate titles:

{titles}

Choose the 5 best recommendations.

For each recommendation:
1. Show the title.
2. Give one short, friendly reason why it's a good match.

Keep the whole response concise and conversational, like a knowledgeable
friend texting a recommendation. No markdown headers.
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text
    except Exception as e:
        return f"Recommendations are temporarily unavailable ({e})."
