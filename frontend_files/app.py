import os

import pandas as pd
import requests
import streamlit as st

# Docker Compose sets this to the backend container's address
BACKEND_URL = os.environ.get("BACKEND_URL", "http://backend:7860").rstrip("/")

st.set_page_config(page_title="ExtraaLearn Lead Conversion", layout="centered")
st.title("ExtraaLearn Lead Conversion Predictor")
st.write("Estimate how likely a lead is to become a paid customer.")

single, batch = st.tabs(["Single prediction", "Batch prediction"])

with single:
    left, right = st.columns(2)
    with left:
        age = st.number_input("Age", 18, 100, 45)
        occupation = st.selectbox("Current occupation", ["Professional", "Unemployed", "Student"])
        interaction = st.selectbox("First interaction", ["Website", "Mobile App"])
        profile = st.selectbox("Profile completed", ["High", "Medium", "Low"])
        activity = st.selectbox("Last activity", ["Email Activity", "Phone Activity", "Website Activity"])
    with right:
        visits = st.number_input("Website visits", 0, 100, 3)
        time_spent = st.number_input("Time spent on website (seconds)", 0, 10000, 700)
        page_views = st.number_input("Page views per visit", 0.0, 50.0, 3.0)
    st.write("Where did the lead hear about ExtraaLearn?")
    flags = {
        "print_media_type1": st.checkbox("Newspaper"),
        "print_media_type2": st.checkbox("Magazine"),
        "digital_media": st.checkbox("Digital media"),
        "educational_channels": st.checkbox("Educational channels"),
        "referral": st.checkbox("Referral"),
    }

    if st.button("Predict", type="primary"):
        lead = {
            "age": age, "current_occupation": occupation, "first_interaction": interaction,
            "profile_completed": profile, "website_visits": visits,
            "time_spent_on_website": time_spent, "page_views_per_visit": page_views,
            "last_activity": activity, **{k: "Yes" if v else "No" for k, v in flags.items()},
        }
        try:
            response = requests.post(f"{BACKEND_URL}/v1/predict", json=lead, timeout=30)
            response.raise_for_status()
            result = response.json()
            st.metric("Conversion probability", f"{result['conversion_probability']:.1%}")
            if result["prediction"] == "Converted":
                st.success("Likely to convert: prioritise this lead")
            else:
                st.info("Unlikely to convert: keep in low-cost nurturing")
        except requests.RequestException as error:
            st.error(f"The backend request failed: {error}")

with batch:
    file = st.file_uploader("Upload a CSV with the same columns as the training data", type="csv")
    if file and st.button("Predict batch"):
        try:
            response = requests.post(f"{BACKEND_URL}/v1/predictbatch",
                                     files={"file": (file.name, file.getvalue(), "text/csv")}, timeout=120)
            response.raise_for_status()
            st.dataframe(pd.DataFrame(response.json()))
        except requests.RequestException as error:
            st.error(f"The backend request failed: {error}")
