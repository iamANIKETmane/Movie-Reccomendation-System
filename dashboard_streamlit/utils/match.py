"""Fuzzy column mapping helpers for the Streamlit import workflow.

Purpose:
    Suggest best-fit database column names for user supplied headers when
    importing spreadsheets through the dashboard.

Usage:
    from dashboard_streamlit.utils.match import fuzzy_match_columns

    mapping = fuzzy_match_columns(user_headers, db_headers)

Key Sections:
    - fuzzy_match_columns: wraps difflib to return matched and unmatched sets.
"""
import difflib
from typing import List, Dict, Tuple

def fuzzy_match_columns(
    user_columns: List[str],
    reference_columns: List[str],
    cutoff: float = 0.5
) -> Dict[str, Dict[str, str] | List[str]]:
    """
    Match user-provided column names to existing reference column names using fuzzy matching.

    Returns:
        {
            "matched": {user_column: reference_column, ...},
            "unmatched": [user_column1, user_column2, ...]
        }
    """
    matched = {}
    unmatched = []

    for col in user_columns:
        matches = difflib.get_close_matches(col, reference_columns, n=1, cutoff=cutoff)
        if matches:
            matched[col] = matches[0]
        else:
            unmatched.append(col)

    return {
        "matched": matched,
        "unmatched": unmatched
    }

