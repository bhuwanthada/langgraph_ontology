from langgraph.prebuilt import ToolAgent
from utils.embedding_utils import find_top_k_matches
import pandas as pd

df = pd.read_csv("risk_opportunity_100_records.csv")

CATEGORIES = df["Category"].unique().tolist()
LEVEL1 = df["Level 1 Category"].unique().tolist()
LEVEL2 = df["Level 2 Category"].unique().tolist()

def classify_rfp_text(rfp_text: str) -> dict:
    matched_categories = find_top_k_matches(rfp_text, CATEGORIES, k=3)
    matched_lvl1 = find_top_k_matches(rfp_text, LEVEL1, k=3)
    matched_lvl2 = find_top_k_matches(rfp_text, LEVEL2, k=3)
    return {
        "Category": matched_categories,
        "Level1": matched_lvl1,
        "Level2": matched_lvl2
    }