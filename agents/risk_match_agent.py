from utils.embedding_utils import find_top_k_matches
from typing import Tuple


def classify_rfp_text(rfp_text: str) -> Tuple:
    similar_search_content, project_ids = find_top_k_matches(rfp_text, top_k=5)
    return similar_search_content, project_ids