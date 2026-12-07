import re
from typing import List, Tuple

AMENITY_DICTIONARY = [
    "covered parking", "parking", "power backup", "24x7 security", "security",
    "gym", "gymnasium", "swimming pool", "pool", "clubhouse", "lift", "elevator",
    "cctv", "children play area", "play area", "rainwater harvesting",
    "intercom", "visitor parking", "landscaped garden", "garden", "jogging track",
    "wifi", "wi-fi", "air conditioning", "balcony", "terrace", "modular kitchen"
]

BLOCKED_BIAS_PHRASES = [
    "bachelors only", "no bachelors", "vegetarians only", "only for",
    "certain community", "specific community", "caste", "religion"
]

BLOCKED_HYPE_PHRASES = [
    "guaranteed return", "double your money", "skyrocket", "price will rise",
    "assured appreciation", "100% profit"
]


def extract_row_amenities(raw_amenities: str) -> List[str]:
    if not raw_amenities or str(raw_amenities).strip().lower() in ("", "none", "nan"):
        return []
    return [part.strip().lower() for part in str(raw_amenities).split(";") if part.strip()]


def verify_description_facts(description: str, row_amenities: str) -> Tuple[bool, List[str]]:
    lowered = description.lower()
    allowed_list = extract_row_amenities(row_amenities)
    allowed_joined = " | ".join(allowed_list)

    invented: List[str] = []
    for kw in AMENITY_DICTIONARY:
        if re.search(r"\b" + re.escape(kw) + r"\b", lowered):
            if kw not in allowed_joined:
                invented.append(kw)

    return len(invented) == 0, invented


def check_responsible_ai_rules(text: str) -> Tuple[bool, str]:
    lowered = text.lower()
    for phrase in BLOCKED_BIAS_PHRASES:
        if phrase in lowered:
            return False, f"Blocked discriminatory wording: '{phrase}'"
    for phrase in BLOCKED_HYPE_PHRASES:
        if phrase in lowered:
            return False, f"Blocked speculative return claim: '{phrase}'"
    return True, "Passed Responsible AI checks"
