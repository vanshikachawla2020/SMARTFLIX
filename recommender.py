from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class Recommender:

    def __init__(self, csv_file):

        csv_path = Path(csv_file)

        if not csv_path.exists():
            raise FileNotFoundError(
                f"Dataset not found:\n{csv_path}"
            )

        self.df = pd.read_csv(csv_path)

        # Fill missing values
        for col in ["title", "listed_in", "description", "cast", "director"]:
            if col in self.df.columns:
                self.df[col] = self.df[col].fillna("")
            else:
                self.df[col] = ""

        # Create text used for similarity
        self.df["combined"] = (
            self.df["listed_in"] + " " +
            self.df["description"] + " " +
            self.df["cast"] + " " +
            self.df["director"]
        )

        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.matrix = self.vectorizer.fit_transform(self.df["combined"])

    def get_candidates(self, title, n=10):
        """
        Returns the n most similar titles to `title`, including a
        0-100 'match' score derived from cosine similarity so the UI
        can show a real, data-backed rating rather than a fake one.
        """

        query = title.strip().lower()

        matches = self.df[self.df["title"].str.lower() == query]

        if matches.empty:
            matches = self.df[
                self.df["title"].str.lower().str.contains(query, na=False)
            ]

        if matches.empty:
            return None

        idx = matches.index[0]
        matched_title = self.df.loc[idx, "title"]

        scores = cosine_similarity(self.matrix[idx, :], self.matrix).flatten()

        order = scores.argsort()[::-1]
        order = [i for i in order if i != idx][:n]

        result = self.df.iloc[order][
            ["title", "listed_in", "description"]
        ].copy()

        result["match"] = [round(float(scores[i]) * 100) for i in order]
        result.attrs["matched_title"] = matched_title

        return result
