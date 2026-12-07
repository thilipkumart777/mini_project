import streamlit as st
from src.settings import ROLE_AGENT, ROLE_BUYER
from src.auth.role_manager import sign_in_as


def show_role_login() -> None:
    st.title("PropWise — Real Estate Listing Assistant")
    st.write(
        "Choose your user workspace below. **Real Estate Agents** upload CSV inventory, add properties, "
        "and generate fact-verified listing copy. **Property Buyers** filter properties with plain-English AI "
        "search and inspect locality price benchmarks."
    )
    st.divider()

    col_agent, col_buyer = st.columns(2, gap="large")
    with col_agent:
        with st.container(border=True):
            st.subheader("Real Estate Agent (Seller / Admin)")
            st.markdown(
                "- Upload & validate `property_listings.csv` files\n"
                "- Add new property inventory rows\n"
                "- Generate & copy 70-word fact-checked descriptions\n"
                "- Inspect Pandas locality pricing averages"
            )
            agent_name = st.text_input("Agent Name", value="Dinesh (Agent)", key="login_agent_name")
            if st.button("Continue as Real Estate Agent", type="primary", use_container_width=True):
                sign_in_as(ROLE_AGENT, agent_name)
                st.rerun()

    with col_buyer:
        with st.container(border=True):
            st.subheader("Property Buyer (Customer)")
            st.markdown(
                "- Search properties using natural-language sentences\n"
                "- Edit extracted JSON filters & refine in sidebar\n"
                "- Compare property price/sq.ft against locality average\n"
                "- Generate & copy verified property summaries"
            )
            buyer_name = st.text_input("Buyer Name", value="Karthik (Buyer)", key="login_buyer_name")
            if st.button("Continue as Property Buyer", type="primary", use_container_width=True):
                sign_in_as(ROLE_BUYER, buyer_name)
                st.rerun()
