
import streamlit as st
import pandas as pd
import requests

# =========================================================
# CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="WildTrack AI | Monitoring",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:5000/api"

# =========================================================
# STYLE PERSONNALISE
# =========================================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
/* Améliorer la visibilité des titres des indicateurs */
[data-testid="stMetricLabel"] {
    color: #EAF2F8 !important;
    font-weight: 600 !important;
}

/* Valeurs des indicateurs */
[data-testid="stMetricValue"] {
    color: #63E6A5 !important;
    font-weight: 700 !important;
}

/* Textes dans les cartes */
[data-testid="stMetric"] {
    background-color: #1B2B3C !important;
    border: 1px solid #34495E !important;
    border-radius: 16px !important;
    padding: 20px !important;
}

/* Titres et textes généraux */
.stMarkdown, .stMarkdown p, .stMarkdown li {
    color: #EAF2F8;
}

/* Titres des sections */
h1, h2, h3 {
    color: #F4F8FC !important;
}
    .stApp {
        background: linear-gradient(135deg, #0b1220 0%, #101b2d 100%);
        color: #e5edf5;
    }

    [data-testid="stSidebar"] {
        background: #101a29;
        border-right: 1px solid #26384a;
    }

    [data-testid="stSidebar"] * {
        color: #e5edf5;
    }

    .main-title {
        font-size: 38px;
        font-weight: 800;
        color: #f0fdf4;
        margin-bottom: 0;
    }

    .subtitle {
        color: #9aafc2;
        font-size: 15px;
        margin-top: 5px;
    }

    .section-title {
        color: #d9fbe8;
        font-size: 23px;
        font-weight: 700;
        margin: 15px 0;
    }

    div[data-testid="stMetric"] {
        background: #172638;
        border: 1px solid #29445a;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.15);
    }

    div[data-testid="stMetricLabel"] {
        color: #a9bdce;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #5ee0a0;
        font-weight: 800;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #29445a;
        border-radius: 12px;
        overflow: hidden;
    }

    div.stButton > button {
        border-radius: 9px;
        border: 1px solid #2c9b6b;
        background: #176b4a;
        color: white;
        font-weight: 600;
        transition: 0.2s;
    }

    div.stButton > button:hover {
        background: #21865e;
        border-color: #5ee0a0;
        color: white;
    }

    .status-card {
        background: #172638;
        border: 1px solid #29445a;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }

    .footer {
        text-align: center;
        color: #71869a;
        font-size: 12px;
        padding: 25px 0 10px 0;
    }

    div[data-testid="stTabs"] button {
        color: #b7c9d8;
        font-weight: 600;
    }

    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #5ee0a0;
    }

    h1, h2, h3 {
        color: #e8f5ee;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# RECUPERATION DES DONNEES
# =========================================================

def get_data(endpoint):
    try:
        response = requests.get(
            f"{API_URL}/{endpoint}",
            timeout=5
        )
        response.raise_for_status()
        data = response.json()

        if isinstance(data, list):
            return data, True

        return [], False

    except (requests.exceptions.RequestException, ValueError):
        return [], False


# =========================================================
# EN-TETE
# =========================================================

st.markdown(
    '<div class="main-title">🐾 WildTrack AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Système intelligent de surveillance de la faune et de prévention des collisions routières</div>',
    unsafe_allow_html=True
)

st.write("")

# =========================================================
# BARRE LATERALE
# =========================================================

with st.sidebar:
    st.markdown("## 🐾 WildTrack AI")
    st.caption("Wildlife Monitoring System")
    st.markdown("---")

    st.markdown("### Navigation")
    st.write("📊 Vue générale")
    st.write("📡 Mesures des capteurs")
    st.write("🐾 Détections animales")
    st.write("🚨 Gestion des alertes")
    st.write("🛰️ Stations")

    st.markdown("---")

    if st.button("🔄 Actualiser les données", use_container_width=True):
        st.rerun()

    st.caption("Interface de surveillance WildTrack AI")


# =========================================================
# CHARGEMENT
# =========================================================

with st.spinner("Chargement des données WildTrack AI..."):
    stations, stations_ok = get_data("stations")
    measurements, measurements_ok = get_data("measurements")
    detections, detections_ok = get_data("detections")
    alerts, alerts_ok = get_data("alerts")

df_measurements = pd.DataFrame(measurements)
df_detections = pd.DataFrame(detections)
df_alerts = pd.DataFrame(alerts)

api_ok = all([
    stations_ok,
    measurements_ok,
    detections_ok,
    alerts_ok
])

if api_ok:
    st.success("🟢 Connexion au serveur Flask établie.")
else:
    st.error(
        "🔴 Certaines données sont indisponibles. "
        "Vérifie que le serveur Flask fonctionne sur le port 5000."
    )

# =========================================================
# INDICATEURS
# =========================================================

st.markdown('<div class="section-title">📊 Vue générale</div>',
            unsafe_allow_html=True)

unresolved = sum(
    1 for alert in alerts
    if not alert.get("is_resolved", False)
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("📡 Stations", len(stations))
col2.metric("📊 Mesures", len(measurements))
col3.metric("🐾 Détections", len(detections))
col4.metric("🚨 Alertes", len(alerts))

st.write("")

col_a, col_b = st.columns(2)

with col_a:
    st.metric("⚠️ Alertes non résolues", unresolved)

with col_b:
    st.metric("✅ Alertes résolues", len(alerts) - unresolved)

st.markdown("---")

# =========================================================
# ONGLETS
# =========================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Vue générale",
    "📡 Capteurs",
    "🐾 Détections",
    "🚨 Alertes",
    "🛰️ Stations"
])


# =========================================================
# ONGLET 1 : VUE GENERALE
# =========================================================

with tab1:
    st.subheader("Vue d'ensemble du système")

    st.markdown(
        "Bienvenue dans l'interface de surveillance de WildTrack AI. "
        "Consulte les données collectées et les événements détectés."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📡 Activité des capteurs")

        if not df_measurements.empty:
            if "light_level" in df_measurements.columns:
                st.write("Évolution de la luminosité")
                st.line_chart(df_measurements["light_level"])

            if "distance_cm" in df_measurements.columns:
                st.write("Évolution de la distance")
                st.line_chart(df_measurements["distance_cm"])
        else:
            st.info("Aucune mesure disponible.")

    with col2:
        st.markdown("#### 🐾 Détections par animal")

        if (
            not df_detections.empty
            and "animal_class" in df_detections.columns
        ):
            animal_counts = (
                df_detections["animal_class"]
                .value_counts()
                .rename_axis("Animal")
                .reset_index(name="Nombre")
            )

            st.bar_chart(
                animal_counts,
                x="Animal",
                y="Nombre"
            )
        else:
            st.info("Aucune détection disponible.")


# =========================================================
# ONGLET 2 : CAPTEURS
# =========================================================

with tab2:
    st.subheader("📡 Mesures des capteurs")

    if not df_measurements.empty:

        st.dataframe(
            df_measurements,
            use_container_width=True,
            hide_index=True
        )

        chart_data = df_measurements.copy()

        if "timestamp" in chart_data.columns:
            chart_data["timestamp"] = pd.to_datetime(
                chart_data["timestamp"],
                errors="coerce"
            )

            chart_data = (
                chart_data.dropna(subset=["timestamp"])
                .sort_values("timestamp")
                .set_index("timestamp")
            )

        col1, col2 = st.columns(2)

        with col1:
            if "light_level" in chart_data.columns:
                st.markdown("#### ☀️ Luminosité")
                st.line_chart(chart_data["light_level"])

        with col2:
            if "distance_cm" in chart_data.columns:
                st.markdown("#### 📏 Distance")
                st.line_chart(chart_data["distance_cm"])

    else:
        st.info("Aucune mesure de capteur disponible.")


# =========================================================
# ONGLET 3 : DETECTIONS
# =========================================================

with tab3:
    st.subheader("🐾 Détections animales")

    if not df_detections.empty:

        st.dataframe(
            df_detections,
            use_container_width=True,
            hide_index=True
        )

        if "animal_class" in df_detections.columns:
            st.markdown("#### Nombre de détections par animal")

            animal_counts = (
                df_detections["animal_class"]
                .value_counts()
                .rename_axis("Animal")
                .reset_index(name="Nombre de détections")
            )

            st.bar_chart(
                animal_counts,
                x="Animal",
                y="Nombre de détections"
            )

    else:
        st.info("Aucune détection animale disponible.")


# =========================================================
# ONGLET 4 : ALERTES
# =========================================================

with tab4:
    st.subheader("🚨 Gestion des alertes")

    if not df_alerts.empty:

        st.dataframe(
            df_alerts,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("#### Actions sur les alertes")

        for alert in alerts:

            alert_id = alert.get("id")
            risk = str(alert.get("risk_level", "unknown")).lower()
            resolved = alert.get("is_resolved", False)

            if risk == "high":
                risk_color = "🔴"
            elif risk == "medium":
                risk_color = "🟠"
            elif risk == "low":
                risk_color = "🟢"
            else:
                risk_color = "⚪"

            status = "Résolue" if resolved else "Non résolue"

            with st.container(border=True):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(
                        f"**{risk_color} Alerte #{alert_id} — "
                        f"Risque : {risk.upper()}**"
                    )

                    st.caption(f"État : {status}")

                    if alert.get("message"):
                        st.write(alert["message"])

                with col2:
                    if not resolved:
                        if st.button(
                            "✅ Résoudre",
                            key=f"resolve_{alert_id}",
                            use_container_width=True
                        ):
                            try:
                                response = requests.patch(
                                    f"{API_URL}/alerts/{alert_id}/resolve",
                                    timeout=5
                                )
                                response.raise_for_status()

                                st.success(
                                    f"Alerte #{alert_id} résolue."
                                )
                                st.rerun()

                            except requests.exceptions.RequestException as e:
                                st.error(
                                    f"Erreur lors de la résolution : {e}"
                                )
                    else:
                        st.success("Résolue")

    else:
        st.info("Aucune alerte disponible.")


# =========================================================
# ONGLET 5 : STATIONS
# =========================================================

with tab5:
    st.subheader("🛰️ Stations de surveillance")

    if stations:
        df_stations = pd.DataFrame(stations)

        st.dataframe(
            df_stations,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Aucune station disponible.")


# =========================================================
# PIED DE PAGE
# =========================================================

st.markdown("---")

st.markdown(
    '<div class="footer">'
    '🐾 WildTrack AI | Système intelligent de surveillance de la faune'
    '<br>Projet Master 2 I2A – Intelligence Artificielle Appliquée'
    '</div>',
    unsafe_allow_html=True
)
