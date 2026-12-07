import html
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd


def copy_description_button(text: str, uid: str = "copy") -> None:
    safe_text = html.escape(text).replace("\n", " ")
    components.html(
        f"""
        <div style="margin: 4px 0 8px 0;">
            <button onclick="
                navigator.clipboard.writeText(document.getElementById('src-{uid}').innerText);
                this.innerText = 'Copied!';
                this.style.backgroundColor = '#15803d';
                setTimeout(() => {{
                    this.innerText = 'Copy Description';
                    this.style.backgroundColor = '#1d4ed8';
                }}, 1800);
            " style="
                background-color: #1d4ed8;
                color: #ffffff;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
            ">Copy Description</button>
            <span id="src-{uid}" style="display:none;">{safe_text}</span>
        </div>
        """,
        height=46,
    )


def property_listing_card(row: pd.Series) -> None:
    diff = float(row["diff_vs_avg_pct"])
    if diff > 1.0:
        delta_label = f"{abs(diff):.1f}% above locality avg"
    elif diff < -1.0:
        delta_label = f"{abs(diff):.1f}% below locality avg"
    else:
        delta_label = "At locality average"

    amenities_raw = str(row["amenities"]).strip()
    amenities_display = amenities_raw.replace(";", ", ") if amenities_raw else "None listed"

    with st.container(border=True):
        c1, c2, c3 = st.columns([2.3, 1.2, 1.5])
        with c1:
            st.markdown(f"#### {int(row['bhk'])} BHK in {row['locality']} (`{row['listing_id']}`)")
            st.caption(f"Built-up Area: **{int(row['area_sqft']):,} sq. ft.** | Furnishing: **{row['furnishing']}**")
            st.write(f"**Amenities:** {amenities_display}")
        with c2:
            st.metric("Price", f"₹ {row['price_lakhs']:.2f} L")
        with c3:
            st.metric(
                "Price / Sq. Ft.",
                f"₹ {row['price_per_sqft']:,.0f}",
                delta=delta_label,
                delta_color="inverse",
            )


def render_responsible_ai_footer() -> None:
    st.divider()
    st.caption(
        "**Responsible AI Notice:** All counts, price-per-sq.-ft. metrics, and locality averages are "
        "computed deterministically with Pandas. Descriptions use only listed row facts without speculative "
        "return claims or demographic targeting."
    )
