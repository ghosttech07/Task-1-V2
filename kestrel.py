"""Shared model code: text cleaning, pipeline, team-name mapping."""
import re
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder

# Decision: output the CURRENT team names (renames effective 15 Jan 2026; test data is Jul-Sep 2026).
RENAME = {"Installations": "Installs & Demo", "Consumables": "Filters & Consumables"}
TEAMS = ["Installs & Demo", "Repairs", "Filters & Consumables", "Billing",
         "Returns & Replacement", "Warranty Claims", "Product Advice"]
META = ["channel", "product_family", "warranty_status"]
CONF_THRESHOLD = 0.90  # below this the service says "send to human triage"

def clean_text(s: str) -> str:
    # Legacy Zoho rows carry mojibake (e.g. 'â€¦'); strip non-ASCII, lowercase.
    return re.sub(r"\s+", " ", re.sub(r"[^\x00-\x7f]+", " ", str(s))).strip().lower()

def prepare(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["txt"] = df["request_text"].map(clean_text)
    for c in META:
        df[c] = df[c].fillna("unknown").astype(str)
    return df

def build_pipeline(char=False, C=10) -> Pipeline:
    parts = [("w", TfidfVectorizer(ngram_range=(1, 3), min_df=2, sublinear_tf=True), "txt")]
    if char:
        parts.append(("ch", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=3, sublinear_tf=True), "txt"))
    parts.append(("m", OneHotEncoder(handle_unknown="ignore"), META))
    return make_pipeline(ColumnTransformer(parts), LogisticRegression(C=C, max_iter=4000))
