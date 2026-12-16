
import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Smart Calf Monitor",
    page_icon="🦵",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).parent

HUMAN_IMAGE = BASE_DIR / "human-silhouette-medical.png"
CALF_IMAGE = BASE_DIR / "calf.png"

# ---------------- SESSION STATE ----------------

if "selected_test" not in st.session_state:
    st.session_state.selected_test = None

if "running" not in st.session_state:
    st.session_state.running = False

if "history" not in st.session_state:
    st.session_state.history = []

if "show_history" not in st.session_state:
    st.session_state.show_history = False

# ---------------- COLOURS AND DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #F8F6FC;
}

h1, h2, h3 {
    color: #55436F;
}

p, label {
    color: #51465E;
}

div.stButton > button {
    border-radius: 12px;
    border: 1px solid #C8B5E5;
    background-color: white;
    color: #634C82;
    font-weight: 600;
    min-height: 42px;
}

div.stButton > button:hover {
    background-color: #EDE5F7;
    border-color: #9D83C4;
    color: #49365F;
}

.metric-card {
    background: white;
    border: 1px solid #E5DCEF;
    border-radius: 14px;
    padding: 14px;
    text-align: center;
    margin-bottom: 10px;
}

.metric-value {
    color: #72569A;
    font-size: 27px;
    font-weight: bold;
}

.metric-label {
    color: #81758E;
    font-size: 13px;
}

.test-card {
    background: white;
    border: 1px solid #E5DCEF;
    border-radius: 15px;
    padding: 16px;
    margin-bottom: 10px;
}

hr {
    border-color: #E5DCEF;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------

st.title("Smart Calf Muscle Injury Monitor")
st.caption("Movement Monitoring and Rehabilitation Progress")

st.markdown("---")

# ---------------- HOME SCREEN ----------------

if st.session_state.selected_test is None:

    left, right = st.columns([1, 1], gap="large")

    with left:
        st.subheader("Body Overview")

        if HUMAN_IMAGE.exists():
            st.image(
    str(HUMAN_IMAGE),
    width=300
)
        else:
            st.error("human-silhouette-medical.png not found.")

        st.caption("Sensor placement: Calf and ankle")

    with right:
        st.subheader("Select Rehabilitation Test")

        st.markdown("""
        <div class="test-card">
            <h3>Single-leg Heel Raises</h3>
            <p>Monitor calf movement, ankle motion and repetitions.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Start Heel Raise Test", use_container_width=True):
            st.session_state.selected_test = "Single-leg Heel Raises"
            st.session_state.show_history = False
            st.rerun()

        st.markdown("""
        <div class="test-card">
            <h3>Knee-to-wall Lunges</h3>
            <p>Monitor ankle dorsiflexion mobility and range of motion.</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Start Knee-to-wall Test", use_container_width=True):
            st.session_state.selected_test = "Knee-to-wall Lunges"
            st.session_state.show_history = False
            st.rerun()

        st.markdown("---")

        if st.button("View Session History", use_container_width=True):
            st.session_state.show_history = not st.session_state.show_history

        if st.session_state.show_history:
            st.subheader("Previous Sessions")

            if st.session_state.history:
                for session in reversed(st.session_state.history):
                    st.write(
                        f"**{session['test']}**  \n"
                        f"{session['date']}  \n"
                        f"{session['result']}"
                    )
                    st.markdown("---")
            else:
                st.info("No saved sessions yet.")

# ---------------- TEST SCREEN ----------------

else:

    st.subheader(st.session_state.selected_test)

    left, right = st.columns([1, 1], gap="large")

    with left:
        st.subheader("Lower Leg Monitoring")

        if CALF_IMAGE.exists():
           st.image(
    str(CALF_IMAGE),
    width=300
)
        else:
            st.error("calf.png not found.")

        st.caption("Lower leg sensor monitoring illustration")

    with right:

        st.subheader("Live Measurements")

        st.info("Demo measurements only. ESP32 sensor connection is not active yet.")

        if st.session_state.selected_test == "Single-leg Heel Raises":

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("""
                <div class="metric-card">
                    <div class="metric-value">--°</div>
                    <div class="metric-label">Ankle Angle</div>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown("""
                <div class="metric-card">
                    <div class="metric-value">--°</div>
                    <div class="metric-label">Range of Motion</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("""
            <div class="metric-card">
                <div class="metric-value">0</div>
                <div class="metric-label">Repetitions</div>
            </div>
            """, unsafe_allow_html=True)

        else:

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("""
                <div class="metric-card">
                    <div class="metric-value">--°</div>
                    <div class="metric-label">Dorsiflexion Angle</div>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown("""
                <div class="metric-card">
                    <div class="metric-value">--°</div>
                    <div class="metric-label">Range of Motion</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("---")

        st.subheader("Test Controls")

        if not st.session_state.running:

            if st.button("Start Test", use_container_width=True):
                st.session_state.running = True
                st.rerun()

        else:

            st.success("Test is running.")

            if st.button("Stop Test", use_container_width=True):
                st.session_state.running = False
                st.rerun()

        if st.button("Save Session", use_container_width=True):

            st.session_state.history.append({
                "test": st.session_state.selected_test,
                "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "result": "Demo session - no sensor readings"
            })

            st.success("Session saved!")

        if st.button("Back to Home", use_container_width=True):
            st.session_state.selected_test = None
            st.session_state.running = False
            st.session_state.show_history = False
            st.rerun()

        if st.button("View Test History", use_container_width=True):
            st.session_state.show_history = not st.session_state.show_history

        if st.session_state.show_history:

            st.subheader("Previous Sessions")

            matching = [
                item for item in st.session_state.history
                if item["test"] == st.session_state.selected_test
            ]

            if matching:
                for item in reversed(matching):
                    st.write(f"**{item['date']}**")
                    st.write(item["result"])
                    st.markdown("---")
            else:
                st.info("No previous sessions for this test.")
