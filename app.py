import os
import sys

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
from src.settings import APP_TITLE, ROLE_AGENT, ROLE_BUYER, get_groq_api_key
from src.auth.role_manager import init_session, sign_out
from src.views.portal_login import show_role_login
from src.views.agent_portal import show_agent_portal
from src.views.buyer_portal import show_buyer_portal
from src.ui.components import render_responsible_ai_footer

st.set_page_config(page_title=APP_TITLE, page_icon="🏠", layout="wide")


def main() -> None:
    init_session()

    if not st.session_state.is_logged_in:
        show_role_login()
        render_responsible_ai_footer()
        return

    with st.sidebar:
        st.markdown(f"### {st.session_state.display_name}")
        st.caption(f"Role: **{st.session_state.active_role}**")
        if not get_groq_api_key():
            st.warning("GROQ_API_KEY not found. Add it to `.streamlit/secrets.toml` or `.env`.")
        if st.button("Switch Role / Logout", use_container_width=True):
            sign_out()
            st.rerun()
        st.divider()

    if st.session_state.active_role == ROLE_AGENT:
        show_agent_portal()
    elif st.session_state.active_role == ROLE_BUYER:
        show_buyer_portal()

    render_responsible_ai_footer()


if __name__ == "__main__":
    main()
