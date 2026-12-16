import base64
import json
import time
import urllib.request
from datetime import datetime
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Smart Calf Muscle Monitoring", page_icon="🦵", layout="wide",
                   initial_sidebar_state="collapsed")

BASE_DIR = Path(__file__).parent
HUMAN_IMAGE = BASE_DIR / "human body.png"
CALF_IMAGE = BASE_DIR / "calf muscle.png"

HEEL = "Single-leg Heel Raises"
KNEE = "Knee-to-wall Lunges"
HISTORY_FILE = BASE_DIR / "history.json"
PATIENTS_FILE = BASE_DIR / "patients.json"
DURATION = 180  # seconds (3 minutes)


def load(path):
    return json.loads(path.read_text()) if path.exists() else []


def store(path, data):
    path.write_text(json.dumps(data, indent=2))

for key, value in {"page": "Dashboard", "selected_test": None, "running": False,
                   "remaining": DURATION, "end_time": 0.0, "esp_ip": ""}.items():
    st.session_state.setdefault(key, value)
st.session_state.history = load(HISTORY_FILE)
patients = load(PATIENTS_FILE)


# ---------------- HELPERS ----------------
def html(code):
    # Join lines so Markdown does not treat indented HTML as a code block
    st.markdown("".join(line.strip() for line in code.splitlines()),
                unsafe_allow_html=True)


def go(page, test=None):
    st.session_state.page = page
    st.session_state.selected_test = test
    reset_timer()


def time_left():
    if st.session_state.running:
        return max(0.0, st.session_state.end_time - time.time())
    return st.session_state.remaining


def start_timer():  # also used to resume
    st.session_state.end_time = time.time() + st.session_state.remaining
    st.session_state.running = True


def pause_timer():
    st.session_state.remaining = time_left()
    st.session_state.running = False


def reset_timer():
    st.session_state.running = False
    st.session_state.remaining = DURATION


@st.fragment(run_every=1)
def show_timer():
    left = time_left()
    if st.session_state.running and left <= 0:
        st.session_state.running = False
        st.session_state.remaining = 0
        st.rerun()
    minutes, seconds = divmod(int(left + 0.999), 60)
    html(f'<div class="timer">{minutes:02d}:{seconds:02d}</div>')
    if left <= 0:
        st.success("Time is up. Save the session.")


def save_session():
    st.session_state.history.append({
        "test": st.session_state.selected_test,
        "patient": st.session_state.get("patient", "Not selected"),
        "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "result": f"Duration {int(DURATION - time_left())} s - no sensor readings",
    })
    store(HISTORY_FILE, st.session_state.history)
    st.toast("Saved to History")


@st.cache_data(ttl=5)
def esp32_online(ip):
    if not ip:
        return False
    try:
        with urllib.request.urlopen(f"http://{ip}/status", timeout=1) as r:
            return r.read().strip() == b"OK"
    except Exception:
        return False


def picture(path, css_class):
    if path.exists():
        data = base64.b64encode(path.read_bytes()).decode()
        html(f'<div class="{css_class}"><img src="data:image/png;base64,{data}"></div>')
    else:
        st.error(f"{path.name} not found.")


def show_history():
    items = st.session_state.history
    if not items:
        st.info("No saved sessions yet. Start a test and press Save Session.")
    for s in reversed(items):
        with st.container(border=True):
            st.markdown(f"**{s['test']}**  \nPatient: {s.get('patient', '-')}  \n{s['date']}  \n{s['result']}")


def metric(title, note, status):
    html(f"""<div class="metric">
        <b>{title}</b><div class="value">--°</div>
        <div class="muted">{note}</div><span class="chip">{status}</span></div>""")


# ---------------- DESIGN ----------------
st.markdown("""
<style>
.stApp {background:#F5F8FA;}
header[data-testid="stHeader"] {display:none;}
.block-container {max-width:1240px; padding-top:1rem;}
h1,h2,h3,p,b {color:#17263C;}
div.stButton > button {border-radius:8px; border:1px solid #D5DEE7;
    background:white; color:#17263C;}
div.stButton > button p {color:inherit; font-weight:600;}
div.stButton > button[kind="primary"] {border:none; color:white;
    background:linear-gradient(90deg,#2563C9,#12958A);}
.st-key-nav {background:white; border:1px solid #E1E8EF; border-radius:12px;
    padding:10px 16px;}
.st-key-nav button[kind="tertiary"] {border:none; background:none;}
[class*="st-key-card"] {background:white; border-radius:12px;}
.brand {font-size:20px; font-weight:800; color:#17263C;}
.muted {color:#66758A; font-size:13px;}
.pill {display:inline-block; padding:5px 12px; border-radius:20px; font-size:13px;
    border:1px solid #F0D58A; background:#FFF8E1; color:#8A6100;}
.chip {display:inline-block; margin:6px 6px 0 0; padding:3px 10px;
    border-radius:20px; background:#EEF2F6; color:#44546A; font-size:12px;}
.body-box, .leg-box {border-radius:10px; display:flex; justify-content:center;
    padding:16px; margin-bottom:8px;}
.body-box {background:linear-gradient(135deg,#2C6495,#1C9E8F);}
.leg-box {background:linear-gradient(135deg,#E6F2F0,#EEF3F8);}
.body-box img {height:340px; max-width:100%; object-fit:contain;}
.leg-box img {height:430px; max-width:100%; object-fit:contain;}
.icon {font-size:40px; background:#E8F3F5; border-radius:12px; text-align:center;
    padding:8px 0;}
.metric {border:1px solid #E1E8EF; border-radius:10px; padding:14px;
    margin-bottom:8px;}
.icon-img img {width:72px; height:72px; object-fit:contain;}
.timer {font-size:56px; font-weight:800; text-align:center; color:#17263C;}
.value {font-size:32px; font-weight:800; color:#17263C;}
</style>
""", unsafe_allow_html=True)

# ---------------- TOP NAVIGATION ----------------
with st.container(key="nav"):
    cols = st.columns([2.2, 1.2, 0.8, 0.9, 1, 1, 2.6], vertical_alignment="center")
    cols[0].markdown('<div class="brand">USM</div>',
                     unsafe_allow_html=True)
    for col, name in zip(cols[1:6], ["Dashboard", "Tests", "History",
                                     "Patients", "Settings"]):
        col.button(name, key=f"nav_{name}", on_click=go, args=(name,),
                   type="primary" if st.session_state.page == name else "tertiary")
    online = esp32_online(st.session_state.esp_ip)
    status = "ESP32: Connected" if online else "ESP32: Disconnected (Demo)"
    cols[6].markdown(f'<span class="pill">{status}</span>', unsafe_allow_html=True)

page = st.session_state.page
test = st.session_state.selected_test

# ---------------- DASHBOARD / TEST SELECTION ----------------
if page == "Dashboard" or (page == "Tests" and test is None):
    st.title("Smart Calf Muscle Monitoring")
    st.write("Select a test to begin monitoring patient biomechanics and range of motion.")
    left, right = st.columns([1, 2], gap="medium")

    with left, st.container(border=True, key="card_body"):
        st.subheader("Body Overview")
        picture(HUMAN_IMAGE, "body-box")
        st.caption("Sensor placement: Calf and ankle (ESP32 Node 1)")

    with right:
        st.subheader("Select Rehabilitation Test")
        tests = [
            (HEEL, "single leg icon.png", "Monitor calf movement, ankle motion and repetitions.",
             ["Calf Strength", "Rep Counting"], "Start Heel Raise Test"),
            (KNEE, "knee icon.png", "Monitor ankle dorsiflexion mobility and range of motion.",
             ["Mobility", "Dorsiflexion"], "Start Knee-to-wall Test"),
        ]
        for i, (name, icon, text, tags, label) in enumerate(tests):
            with st.container(border=True, key=f"card_test{i}"):
                a, b, c = st.columns([1, 4, 2.4], vertical_alignment="center")
                with a:
                    picture(BASE_DIR / icon, "icon-img")
                chips = "".join(f'<span class="chip">{t}</span>' for t in tags)
                with b:
                    html(f'<b style="font-size:20px">{name}</b><br>{text}<br>{chips}')
                c.button(f"{label} ▷", key=f"start{i}", type="primary",
                         width="stretch", on_click=go, args=("Tests", name))


# ---------------- TEST SCREEN ----------------
elif page == "Tests":
    a, b = st.columns([4, 1], vertical_alignment="bottom")
    a.title("Lower Leg Monitoring")
    a.write(f"{test}: ankle motion and range of motion tracking.")
    b.button("‹ Back to Test Selection", width="stretch", on_click=go, args=("Tests",))
    left, right = st.columns(2, gap="medium")

    with left, st.container(border=True, key="card_leg"):
        st.subheader("Musculoskeletal View")
        st.caption("Calf and ankle complex")
        picture(CALF_IMAGE, "leg-box")
        html('<span class="chip">Target: Gastrocnemius and soleus</span>'
             '<span class="chip">Sensor: ESP32 Node 1</span>')

    with right:
        with st.container(border=True, key="card_live"):
            st.subheader("Live Measurements")
            st.info("Demo measurements only. ESP32 sensor connection is not active yet.",
                    icon="⚠️")
            m1, m2 = st.columns(2)
            with m1:
                if test == HEEL:
                    metric("Ankle Angle", "Live sensor value", "Awaiting calibration")
                else:
                    metric("Dorsiflexion Angle", "Example target: 15° - 20°",
                           "Awaiting calibration")
            with m2:
                metric("Range of Motion", "Example baseline: 35°", "Pending test")
            if test == HEEL:
                st.metric("Repetitions", 0)

        with st.container(border=True, key="card_controls"):
            st.subheader("Test Controls")
            names = [f"{p['name']} ({p['id']})" for p in patients]
            st.selectbox("Patient", names or ["Not selected"], key="patient")
            show_timer()
            if st.session_state.running:
                st.button("⏸ Pause", type="primary", width="stretch", on_click=pause_timer)
            elif 0 < st.session_state.remaining < DURATION:
                st.button("▷ Resume", type="primary", width="stretch", on_click=start_timer)
            elif st.session_state.remaining == DURATION:
                st.button("▷ Start Test", type="primary", width="stretch", on_click=start_timer)
            st.button("↺ Reset Timer", width="stretch", on_click=reset_timer)
            st.button("Save Session", width="stretch", on_click=save_session)
            st.button("View Test History", width="stretch",
                      on_click=go, args=("History",))
            st.button("Back to Home", width="stretch", on_click=go, args=("Dashboard",))

# ---------------- OTHER PAGES ----------------
elif page == "History":
    st.title("Session History")
    show_history()

elif page == "Patients":
    st.title("Patients")
    with st.form("new_patient", clear_on_submit=True):
        st.subheader("Add New Patient")
        a, b = st.columns(2)
        name = a.text_input("Full name")
        pid = b.text_input("Patient ID")
        age = a.number_input("Age", 1, 120, 25)
        gender = b.selectbox("Gender", ["Female", "Male"])
        phone = a.text_input("Phone number")
        leg = b.selectbox("Injured leg", ["Left", "Right", "Both"])
        injury = a.date_input("Date of injury", format="DD/MM/YYYY")
        notes = st.text_area("Notes")
        if st.form_submit_button("Add Patient", type="primary"):
            if not name.strip() or not pid.strip():
                st.error("Enter the full name and patient ID.")
            elif any(p["id"] == pid.strip() for p in patients):
                st.error("This patient ID already exists.")
            else:
                patients.append({"name": name.strip(), "id": pid.strip(), "age": age,
                                 "gender": gender, "phone": phone, "leg": leg,
                                 "injury": injury.strftime("%d/%m/%Y"), "notes": notes})
                store(PATIENTS_FILE, patients)
                st.success("Patient added.")
    st.subheader("Patient List")
    if patients:
        st.dataframe(patients, width="stretch")
        chosen = st.selectbox("Remove a patient (by ID)", [p["id"] for p in patients])
        if st.button("Remove Patient"):
            store(PATIENTS_FILE, [p for p in patients if p["id"] != chosen])
            st.rerun()
    else:
        st.info("No patients yet. Add one above.")

elif page == "Settings":
    st.title("Settings")
    ip = st.text_input("ESP32 IP address", st.session_state.esp_ip,
                       placeholder="192.168.1.50")
    if st.button("Connect", type="primary"):
        st.session_state.esp_ip = ip.strip()
        esp32_online.clear()
        st.rerun()

else:
    st.title(page)
    st.info(f"The {page.lower()} page is not built yet.")
