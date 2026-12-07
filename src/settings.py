import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

APP_TITLE = "PropWise | Real Estate Listing Assistant"
DEFAULT_CSV_PATH = os.path.join("data", "property_listings.csv")
PROMPTS_DIR = "prompts"

PRIMARY_GROQ_MODEL = "openai/gpt-oss-20b"
FALLBACK_GROQ_MODEL = "llama-3.3-70b-versatile"

REQUIRED_COLUMNS = [
    "listing_id",
    "locality",
    "bhk",
    "area_sqft",
    "price_lakhs",
    "furnishing",
    "amenities",
]

ROLE_AGENT = "Real Estate Agent (Seller / Admin)"
ROLE_BUYER = "Property Buyer (Customer)"


def get_groq_api_key() -> str:
    """Load GROQ_API_KEY securely from st.secrets or .env without hardcoding."""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
        if key:
            return str(key).strip()
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "").strip()
