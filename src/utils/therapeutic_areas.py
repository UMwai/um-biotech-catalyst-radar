"""Keyword-based therapeutic area classification."""

from __future__ import annotations

# Therapeutic area keywords for classification
THERAPEUTIC_AREA_KEYWORDS = {
    "oncology": [
        "cancer",
        "tumor",
        "carcinoma",
        "lymphoma",
        "leukemia",
        "melanoma",
        "oncology",
    ],
    "rare_disease": ["rare", "orphan", "genetic disorder", "inherited"],
    "neurology": [
        "alzheimer",
        "parkinson",
        "epilepsy",
        "multiple sclerosis",
        "neuropathy",
        "neurology",
    ],
    "cardiovascular": [
        "heart",
        "cardiac",
        "hypertension",
        "cardiovascular",
        "coronary",
    ],
    "immunology": [
        "autoimmune",
        "rheumatoid",
        "lupus",
        "psoriasis",
        "crohn",
        "immunology",
    ],
    "infectious_disease": [
        "hiv",
        "hepatitis",
        "tuberculosis",
        "covid",
        "virus",
        "bacterial infection",
    ],
}


def classify_therapeutic_area(condition: str) -> str:
    """Classify therapeutic area based on condition keywords.

    Args:
        condition: Condition/indication string

    Returns:
        Therapeutic area name (e.g., "oncology", "rare_disease")
        Returns "default" if no match found
    """
    if not condition:
        return "default"

    condition_lower = condition.lower()

    for area, keywords in THERAPEUTIC_AREA_KEYWORDS.items():
        if any(keyword in condition_lower for keyword in keywords):
            return area

    return "default"
