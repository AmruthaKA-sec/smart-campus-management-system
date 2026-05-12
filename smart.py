import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.linear_model import LinearRegression
from streamlit_autorefresh import st_autorefresh
import plotly.express as px
import hashlib

# ======================================================
# PAGE CONFIG
# ======================================================

st.set_page_config(
    page_title="Smart Campus Management System",
    page_icon="🏫",
    layout="wide"
)

# ======================================================
# AUTO REFRESH
# ======================================================

st_autorefresh(interval=5000, key="refresh")

# ======================================================
# BEAUTIFUL LIGHT THEME CSS
# ======================================================

PAGE_BG = """
<style>

[data-testid="stAppViewContainer"]{
    background: linear-gradient(135deg,#e0f2fe,#f8fafc,#dbeafe);
}

[data-testid="stSidebar"]{
    background: linear-gradient(180deg,#2563eb,#7c3aed);
}

h1,h2,h3,h4,h5,h6,p,label{
    color:#1e293b !important;
}

.block{
    background: rgba(255,255,255,0.75);
    padding:20px;
    border-radius:22px;
    box-shadow:0 8px 24px rgba(0,0,0,0.15);
    margin-bottom:20px;
    backdrop-filter: blur(10px);
}

.stButton>button{
    background: linear-gradient(90deg,#2563eb,#7c3aed);
    color:white;
    border:none;
    border-radius:12px;
    height:45px;
    font-weight:600;
}

div[data-baseweb="select"]{
    background:white;
    border-radius:12px;
}

</style>
"""

st.markdown(PAGE_BG, unsafe_allow_html=True)

# ======================================================
# LOGIN SYSTEM
# ======================================================

USERS = {
    "admin": hashlib.sha256("admin123".encode()).hexdigest()
}

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "current_user" not in st.session_state:
    st.session_state.current_user = ""

def verify_login(username, password):
    hashed = hashlib.sha256(password.encode()).hexdigest()
    return username in USERS and USERS[username] == hashed

def show_login():

    st.markdown("""
    <div style='text-align:center;margin-top:50px;'>
        <h1>🏫 Smart Campus Management System</h1>
        <h3>AI Powered Smart Monitoring Dashboard</h3>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns([1,2,1])

    with c2:

        st.markdown("<div class='block'>", unsafe_allow_html=True)

        username = st.text_input("👤 Username")

        password = st.text_input(
            "🔒 Password",
            type="password"
        )

        if st.button("🚀 Login", use_container_width=True):

            if verify_login(username, password):

                st.session_state.authenticated = True
                st.session_state.current_user = username

                st.success("Login Successful")

                st.rerun()

            else:
                st.error("Invalid Username or Password")

        st.info("Demo Login → admin / admin123")

        st.markdown("</div>", unsafe_allow_html=True)

if not st.session_state.authenticated:
    show_login()
    st.stop()

# ======================================================
# SIDEBAR
# ======================================================

st.sidebar.title("⚙ Controls & Navigation")

st.sidebar.success(
    f"Logged in as: {st.session_state.current_user}"
)

if st.sidebar.button("🚪 Logout"):

    st.session_state.authenticated = False
    st.session_state.current_user = ""

    st.rerun()

page = st.sidebar.radio(
    "Go to",
    [
        "Home",
        "Environment",
        "Water & Energy",
        "Automation Logs",
        "Reports",
        "Assistant"
    ]
)

sensor_mode = st.sidebar.selectbox(
    "Sensor Mode",
    ["Normal","Fast","Very Fast"]
)

# ======================================================
# DATA
# ======================================================

AREAS = [
    "Hostel A",
    "Hostel B",
    "Lab 1",
    "Lab 2",
    "Lecture Hall 1",
    "Lecture Hall 2",
    "Canteen",
    "Admin Building",
    "Library",
    "Water Tank 1",
    "Water Tank 2"
]

if "notifications" not in st.session_state:
    st.session_state.notifications = []

if "energy_saved" not in st.session_state:
    st.session_state.energy_saved = 0

if "points" not in st.session_state:
    st.session_state.points = 0

# ======================================================
# SENSOR SIMULATION
# ======================================================

def generate_data():

    rows = []

    for area in AREAS:

        if "Water Tank" in area:

            rows.append({
                "timestamp": datetime.now(),
                "area": area,
                "people": 0,
                "temperature": None,
                "humidity": None,
                "water_level": np.random.randint(40,100)
            })

        else:

            people = np.random.randint(0,20)

            temp = round(
                np.random.uniform(24,31),
                1
            )

            humidity = round(
                np.random.uniform(45,75),
                1
            )

            rows.append({
                "timestamp": datetime.now(),
                "area": area,
                "people": people,
                "temperature": temp,
                "humidity": humidity,
                "water_level": None
            })

    return pd.DataFrame(rows)

data = generate_data()

# ======================================================
# ML PREDICTION
# ======================================================

def predict_people(current_people):

    x = np.array([[1],[2],[3],[4],[5]])

    y = np.array([
        current_people-2,
        current_people-1,
        current_people,
        current_people+1,
        current_people+2
    ])

    model = LinearRegression()

    model.fit(x,y)

    pred = model.predict([[6]])

    return max(0,int(pred[0]))

# ======================================================
# NOTIFICATIONS
# ======================================================

for _, row in data.iterrows():

    if "Water Tank" in row["area"]:

        msg = f"💧 {row['area']} Water Level: {row['water_level']}%"

    else:

        if row["people"] == 0:

            msg = f"⚡ {row['area']} → No occupancy detected"

            st.session_state.energy_saved += 0.5

            st.session_state.points += 1

        else:

            msg = f"✅ {row['area']} → Systems Running"

    st.session_state.notifications.insert(0,{
        "time": datetime.now().strftime("%H:%M:%S"),
        "area": row["area"],
        "message": msg
    })

# ======================================================
# HOME PAGE
# ======================================================

def show_home():

    st.markdown(f"""
    <div class='block'>
        <h1>🏫 Smart Campus Management System</h1>
        <p><b>Welcome {st.session_state.current_user}</b></p>
        <p>
        Real-Time Smart Monitoring | Intelligent Automation |
        Environmental Analytics
        </p>
    </div>
    """, unsafe_allow_html=True)

    total_people = int(data["people"].sum())

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("👥 Total People", total_people)

    c2.metric(
        "⚡ Energy Saved",
        round(st.session_state.energy_saved,2)
    )

    c3.metric(
        "🏆 Eco Points",
        st.session_state.points
    )

    c4.metric(
        "📡 Sensor Mode",
        sensor_mode
    )

    # ======================================================
    # CSV UPLOAD
    # ======================================================

    st.markdown("<div class='block'>", unsafe_allow_html=True)

    st.subheader("📂 Upload Sensor Dataset")

    uploaded_file = st.file_uploader(
        "Upload CSV File",
        type=["csv"]
    )

    if uploaded_file is not None:

        uploaded_df = pd.read_csv(uploaded_file)

        st.success("✅ Dataset Uploaded Successfully")

        st.dataframe(uploaded_df)

        st.subheader("🚨 Smart Alerts & Automation")

        alerts = []

        for _, row in uploaded_df.iterrows():

            area = row["area"]

            people = row["people"]

            temp = row["temperature"] \
                if pd.notna(row["temperature"]) \
                else None

            humidity = row["humidity"] \
                if pd.notna(row["humidity"]) \
                else None

            water = row["water_level"] \
                if pd.notna(row["water_level"]) \
                else None

            # LIGHTS

            if people == 0:

                alerts.append(
                    f"⚡ {area}: No occupancy → Lights OFF"
                )

            else:

                alerts.append(
                    f"💡 {area}: Occupied → Lights ON"
                )

            # AC

            if temp is not None:

                if temp > 27:

                    alerts.append(
                        f"❄️ {area}: High temperature ({temp}°C) → AC ON"
                    )

                else:

                    alerts.append(
                        f"🌡️ {area}: Temperature Normal"
                    )

            # HUMIDITY

            if humidity is not None:

                if humidity > 70:

                    alerts.append(
                        f"🚨 {area}: High humidity ({humidity}%)"
                    )

            # WATER

            if water is not None:

                if water < 50:

                    alerts.append(
                        f"💧 {area}: LOW Water Level ({water}%)"
                    )

                else:

                    alerts.append(
                        f"💧 {area}: Water Stable ({water}%)"
                    )

            # PREDICTION

            predicted = predict_people(people)

            alerts.append(
                f"📈 {area}: Predicted occupancy after 30 mins → {predicted}"
            )

        for a in alerts:
            st.info(a)

    st.markdown("</div>", unsafe_allow_html=True)

    # ======================================================
    # LIVE SNAPSHOT
    # ======================================================

    st.markdown("<div class='block'>", unsafe_allow_html=True)

    st.subheader("📊 Live Snapshot")

    display_df = data.copy()

    predictions = []

    for _, row in display_df.iterrows():

        if row["people"] is not None:
            predictions.append(
                predict_people(row["people"])
            )

        else:
            predictions.append(None)

    display_df["Predicted (30m)"] = predictions

    st.dataframe(display_df)

    st.markdown("</div>", unsafe_allow_html=True)

# ======================================================
# ENVIRONMENT PAGE
# ======================================================

def show_environment():

    st.markdown("<div class='block'>", unsafe_allow_html=True)

    st.header("🌡 Environment Analytics")

    env_df = data[
        ~data["area"].str.contains("Water Tank")
    ]

    fig1 = px.bar(
        env_df,
        x="area",
        y="temperature",
        color="temperature",
        title="Temperature by Area"
    )

    st.plotly_chart(fig1, use_container_width=True)

    fig2 = px.bar(
        env_df,
        x="area",
        y="humidity",
        color="humidity",
        title="Humidity by Area"
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)

# ======================================================
# WATER & ENERGY
# ======================================================

def show_water_energy():

    st.markdown("<div class='block'>", unsafe_allow_html=True)

    st.header("💧 Water & Energy Monitoring")

    water_df = data[
        data["area"].str.contains("Water Tank")
    ]

    fig = px.bar(
        water_df,
        x="area",
        y="water_level",
        color="water_level",
        title="Water Tank Levels"
    )

    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)

    c1.metric(
        "⚡ Energy Saved",
        round(st.session_state.energy_saved,2)
    )

    c2.metric(
        "🌱 CO₂ Reduced",
        round(st.session_state.energy_saved*0.7,2)
    )

    st.markdown("</div>", unsafe_allow_html=True)

# ======================================================
# AUTOMATION LOGS
# ======================================================

def show_logs():

    st.markdown("<div class='block'>", unsafe_allow_html=True)

    st.header("📜 Automation Logs")

    notif_df = pd.DataFrame(
        st.session_state.notifications
    )

    st.dataframe(notif_df)

    st.markdown("</div>", unsafe_allow_html=True)

# ======================================================
# REPORTS
# ======================================================

def show_reports():

    st.markdown("<div class='block'>", unsafe_allow_html=True)

    st.header("📄 Reports & Insights")

    report = {
        "Total People": int(data["people"].sum()),
        "Energy Saved": round(st.session_state.energy_saved,2),
        "Eco Points": st.session_state.points,
        "Generated At": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    }

    st.json(report)

    st.markdown("</div>", unsafe_allow_html=True)

# ======================================================
# SMART ASSISTANT
# ======================================================

def show_assistant():

    st.markdown("<div class='block'>", unsafe_allow_html=True)

    st.header("🤖 Smart Campus Assistant")

    q = st.text_input("Ask a question")

    if st.button("Ask"):

        q = q.lower()

        if "people" in q or "occupancy" in q:

            st.success(
                f"👥 Current campus occupancy: {int(data['people'].sum())}"
            )

        elif "water" in q or "tank" in q:

            water_df = data[
                data["area"].str.contains("Water Tank")
            ]

            for _, row in water_df.iterrows():

                st.info(
                    f"💧 {row['area']} Water Level: {row['water_level']}%"
                )

        elif "energy" in q or "electricity" in q:

            st.success(
                f"⚡ Energy saved: {round(st.session_state.energy_saved,2)} kWh"
            )

        elif "temperature" in q or "temp" in q:

            avg_temp = round(
                data["temperature"].dropna().mean(),
                2
            )

            st.warning(
                f"🌡 Average temperature: {avg_temp}°C"
            )

        elif "humidity" in q:

            avg_humidity = round(
                data["humidity"].dropna().mean(),
                2
            )

            st.info(
                f"💨 Average humidity: {avg_humidity}%"
            )

        elif "alert" in q or "warning" in q:

            st.error(
                "🚨 Smart monitoring alerts are active"
            )

        elif "ac" in q:

            high_temp = data[
                data["temperature"] > 27
            ]

            st.success(
                f"❄️ AC active in {len(high_temp)} areas"
            )

        elif "light" in q:

            occupied = data[
                data["people"] > 0
            ]

            st.success(
                f"💡 Lights active in {len(occupied)} occupied areas"
            )

        elif "fan" in q:

            occupied = data[
                data["people"] > 0
            ]

            st.success(
                f"🌀 Fans running in {len(occupied)} areas"
            )

        elif "report" in q:

            st.success(
                "📄 Reports contain automation insights and analytics"
            )

        else:

            st.info("""
Try asking about:
- people
- occupancy
- water
- tank
- energy
- electricity
- temperature
- humidity
- alerts
- warning
- AC
- lights
- fan
- reports
""")

    st.markdown("</div>", unsafe_allow_html=True)

# ======================================================
# PAGE ROUTING
# ======================================================

if page == "Home":
    show_home()

elif page == "Environment":
    show_environment()

elif page == "Water & Energy":
    show_water_energy()

elif page == "Automation Logs":
    show_logs()

elif page == "Reports":
    show_reports()

elif page == "Assistant":
    show_assistant()

# ======================================================
# FOOTER
# ======================================================

st.markdown("---")

st.markdown(
    """
    <center>
    <h4>🏫 Smart Campus Management System</h4>
    </center>
    """,
    unsafe_allow_html=True
)