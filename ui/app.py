"""Streamlit UI for restaurant recommendations."""

from __future__ import annotations

import streamlit as st

from ui.api_client import (
    APIClientError,
    check_health,
    fetch_cuisines,
    fetch_locations,
    fetch_recommendations,
    get_api_base_url,
    prioritize_locations,
)

st.set_page_config(
    page_title="Restaurant Recommendations",
    page_icon="🍽️",
    layout="wide",
)

st.title("🍽️ AI Restaurant Recommendations")
st.caption("Zomato-inspired recommendations powered by structured data and an LLM.")

if not check_health():
    st.error(
        "Backend API is not reachable. Start it in a separate terminal:\n\n"
        "`uvicorn src.main:app --reload`"
    )
    st.info(f"Expected API URL: `{get_api_base_url()}`")
    st.stop()

try:
    location_options = prioritize_locations(fetch_locations())
except APIClientError as exc:
    st.error(str(exc))
    st.stop()

if not location_options:
    st.warning("No locations available from the API.")
    st.stop()

if "selected_location" not in st.session_state:
    st.session_state.selected_location = (
        "bangalore" if "bangalore" in location_options else location_options[0]
    )

with st.sidebar:
    st.header("Your preferences")
    with st.form("preferences_form"):
        location = st.selectbox(
            "Location",
            location_options,
            index=location_options.index(st.session_state.selected_location)
            if st.session_state.selected_location in location_options
            else 0,
        )

        try:
            cuisine_options = ["Any"] + fetch_cuisines(location)
        except APIClientError as exc:
            st.error(str(exc))
            cuisine_options = ["Any"]

        budget = st.selectbox("Budget", ["low", "medium", "high"], index=1)
        cuisine_choice = st.selectbox("Cuisine (optional)", cuisine_options)
        min_rating = st.slider("Minimum rating", min_value=0.0, max_value=5.0, value=4.0, step=0.5)
        additional_preferences = st.text_area(
            "Additional preferences",
            placeholder="e.g. family-friendly, quiet place, outdoor seating",
        )
        submitted = st.form_submit_button("Get Recommendations", type="primary")

    st.session_state.selected_location = location

st.subheader("Recommendations")

if not submitted:
    st.info("Set your preferences in the sidebar and click **Get Recommendations**.")
    st.stop()

cuisine = None if cuisine_choice == "Any" else cuisine_choice
rating_filter = min_rating if min_rating > 0 else None

try:
    with st.spinner("Finding the best restaurants for you..."):
        result = fetch_recommendations(
            location=location,
            budget=budget,
            cuisine=cuisine,
            min_rating=rating_filter,
            additional_preferences=additional_preferences or None,
        )
except APIClientError as exc:
    st.error(f"Could not fetch recommendations: {exc}")
    st.stop()

metadata = result.get("metadata", {})
recommendations = result.get("recommendations", [])

col1, col2, col3 = st.columns(3)
col1.metric("Candidates considered", metadata.get("candidate_count", 0))
col2.metric("Results shown", len(recommendations))
col3.metric("AI used", "Yes" if metadata.get("llm_used") else "No")

if metadata.get("fallback_reason"):
    st.warning(f"Fallback mode: {metadata['fallback_reason']}")

if result.get("summary"):
    st.markdown(f"**Summary:** {result['summary']}")

if not recommendations:
    st.warning("No restaurants matched your criteria.")
    suggestions = metadata.get("suggestions", [])
    if suggestions:
        st.markdown("**Suggestions**")
        for suggestion in suggestions:
            st.markdown(f"- {suggestion}")
    st.stop()

for item in recommendations:
    with st.container(border=True):
        header = f"#{item.get('rank')} {item.get('restaurant_name', 'Unknown')}"
        st.markdown(f"### {header}")

        info_col1, info_col2, info_col3 = st.columns(3)
        info_col1.write(f"**Cuisine:** {item.get('cuisine', '—')}")
        rating = item.get("rating")
        info_col2.write(f"**Rating:** {rating if rating is not None else '—'}")
        info_col3.write(f"**Cost:** {item.get('estimated_cost') or '—'}")

        explanation = item.get("explanation")
        if explanation:
            st.markdown(f"**Why this pick:** {explanation}")
