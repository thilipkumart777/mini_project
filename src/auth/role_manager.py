import streamlit as st
import pandas as pd
from src.settings import DEFAULT_CSV_PATH, ROLE_AGENT, ROLE_BUYER
from src.data.csv_loader import load_csv_from_disk


def init_session() -> None:
    if "is_logged_in" not in st.session_state:
        st.session_state.is_logged_in = False
    if "active_role" not in st.session_state:
        st.session_state.active_role = None
    if "display_name" not in st.session_state:
        st.session_state.display_name = ""
    if "listings_df" not in st.session_state:
        df, err = load_csv_from_disk(DEFAULT_CSV_PATH)
        st.session_state.listings_df = df if err is None else pd.DataFrame()
    if "dataset_source" not in st.session_state:
        st.session_state.dataset_source = "Sample CSV (data/property_listings.csv)"


def sign_in_as(role: str, name: str) -> None:
    st.session_state.is_logged_in = True
    st.session_state.active_role = role
    default_label = "Lead Agent" if role == ROLE_AGENT else "Home Buyer"
    st.session_state.display_name = name.strip() if name.strip() else default_label


def sign_out() -> None:
    st.session_state.is_logged_in = False
    st.session_state.active_role = None
    st.session_state.display_name = ""
