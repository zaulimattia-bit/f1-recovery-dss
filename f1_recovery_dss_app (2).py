import streamlit as st
import pandas as pd
import numpy as np

# -----------------------------------------------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="F1 Recovery DSS Suite V3.0",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Motorsport Dark Theme
st.markdown("""
<style>
    .stApp { background-color: #090d16; color: #e2e8f0; }
    .driver-card-green { background: linear-gradient(135deg, #064e3b 0%, #022c22 100%); border: 2px solid #10b981; border-radius: 18px; padding: 24px; text-align: center; }
    .driver-card-yellow { background: linear-gradient(135deg, #78350f 0%, #451a03 100%); border: 2px solid #f59e0b; border-radius: 18px; padding: 24px; text-align: center; }
    .driver-card-orange { background: linear-gradient(135deg, #7c2d12 0%, #431407 100%); border: 2px solid #f97316; border-radius: 18px; padding: 24px; text-align: center; }
    .driver-card-red { background: linear-gradient(135deg, #7f1d1d 0%, #450a0a 100%); border: 2px solid #ef4444; border-radius: 18px; padding: 24px; text-align: center; }
    .action-box { background-color: #111827; border: 1px solid #1f2937; border-radius: 12px; padding: 14px; margin-bottom: 10px; }
    .action-box:hover { border-color: #e11d48; }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# SIDEBAR — ROLE SWITCHER & GLOBAL PRESETS
# -----------------------------------------------------------------------------
st.sidebar.title("F1 DSS Suite V3.0")
st.sidebar.caption("Driver Readiness & Telemetry Engine")

# ROLE SWITCHER TOGGLE
user_role = st.sidebar.radio(
    "🔄 Seleziona Ruolo / Interfaccia:",
    ["📱 Vista Pilota (Driver App)", "🖥️ Vista Staff (Paddock Dashboard)"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.subheader("⚙️ Scenario Presets")

preset = st.sidebar.selectbox(
    "Carica Scenario GP:",
    ["Monza GP (Baseline R0)", "Suzuka GP (Eastbound Arrival R1)", "Qatar GP (Extreme Heat R2)", "Las Vegas/TH3 Crash (Safety Veto R3)"]
)

# Preset Values Setup
if preset == "Monza GP (Baseline R0)":
    default_tz, default_dir, default_hrv, default_pvt, default_temp, default_neck = 0, "WEST", +0.30, 1, 25, 0
elif preset == "Suzuka GP (Eastbound Arrival R1)":
    default_tz, default_dir, default_hrv, default_pvt, default_temp, default_neck = 8, "EAST", -0.75, 8, 28, 1
elif preset == "Qatar GP (Extreme Heat R2)":
    default_tz, default_dir, default_hrv, default_pvt, default_temp, default_neck = 6, "WEST", -1.15, 16, 39, 3
else: # R3 Safety Veto
    default_tz, default_dir, default_hrv, default_pvt, default_temp, default_neck = 9, "EAST", -1.65, 27, 34, 5

# -----------------------------------------------------------------------------
# ALGORITHM ENGINE V3.0
# -----------------------------------------------------------------------------
ctsi_v2 = abs(default_tz) * (1.4 if default_dir == "EAST" else 1.0)
eff_hrv = default_hrv * (1.25 if ctsi_v2 > 5 and default_hrv < 0 else 1.0)
thermal_flag = default_temp > 35

if default_neck >= 5 or eff_hrv < -1.5 or default_pvt > 25:
    status_code, status_title = "R3", "🔴 R3 — RED (SAFETY VETO)"
    status_class = "driver-card-red"
    summary_msg = "SOGLIA DI SICUREZZA SUPERATA · VETO GUIDA IN PISTA E SIMULATORE"
    actions = [
        ("🚨 08:00", "Riposo Assoluto & Isolamento Sensoriale", "Camera oscurata, no schermi, recupero neurale attivo."),
        ("🧊 09:30", "Fisioterapia Acuta Cervicale & Crioterapia", "Decompressione spinale e laserterapia decontratturante."),
        ("👨‍⚕️ 11:30", "Clearance Medica Formale (CMO Check)", "Valutazione clinica obbligatoria prima del rientro in vettura.")
    ]
elif eff_hrv < -1.0 or default_pvt > (10 if thermal_flag else 15) or default_temp > 35 or default_neck >= 3:
    status_code, status_title = "R2", "🟠 R2 — ORANGE (STRESS ELEVATO)"
    status_class = "driver-card-orange"
    summary_msg = "STRESS MULTI-DOMINIO DETECTED · STOP SIMULATORE & TAGLIO PR"
    actions = [
        ("🧊 08:30", "Crioterapia / Cold Water Immersion", "10 min CWI 10-12°C per soppressione infiammazione sistemica."),
        ("🧘 11:00", "Fisioterapia Decompressiva Cervicale (40 min)", "Focus su tratto C3-C7 e catena posteriore."),
        ("🚫 14:00", "Cancellazione Simulatore & Taglio 70% PR", "Tutela prioritaria del riposo tra le sessioni di guida.")
    ]
elif eff_hrv < -0.5 or ctsi_v2 > 4 or default_neck >= 1:
    status_code, status_title = "R1", "🟡 R1 — YELLOW (EARLY STRAIN)"
    status_class = "driver-card-yellow"
    summary_msg = "DESINCRONOSI CIRCADIANA / AFFATICAMENTO LIEVE"
    actions = [
        ("☀️ 08:15", "Esposizione Luce Naturale / Light Therapy", "20 min per riallineamento pacemaker centrale SCN."),
        ("🥤 11:00", "Reintegro Elettrolitico Potenziato (Pre-Session)", "Soluzione ipotonica con Sodio e Potassio."),
        ("😴 14:30", "Power-Nap Controllato (20 min)", "Prima del briefing tecnico pre-qualifica.")
    ]
else:
    status_code, status_title = "R0", "🟢 R0 — GREEN (NOMINAL)"
    status_class = "driver-card-green"
    summary_msg = "PRONTEZZA OTTIMALE · TUTTI I PARAMETRI IN BASELINE"
    actions = [
        ("🏃 08:30", "Warm-Up Neuromuscolare Standard (15 min)", "Mobilità articolare ed attivazione riflessi."),
        ("🥗 12:00", "Nutrizione Post-FP1 & Idratazione Isotonica", "Pasto ad alto indice glicemico controllato."),
        ("🏎️ 15:00", "Via Libera Completo: Pista, Simulatore & Media", "Nessuna restrizione operativa.")
    ]

# -----------------------------------------------------------------------------
# INTERFACE 1: 📱 VISTA PILOTA (DRIVER APP)
# -----------------------------------------------------------------------------
if "Pilota" in user_role:
    st.markdown("<h2 style='text-align: center;'>📱 F1 Driver App — Morning Readiness</h2>", unsafe_allow_html=True)
    st.caption("<p style='text-align: center;'>Pilota: DRV-01 (Car #16) · GP: Monza / Suzuka / Qatar</p>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Hero Card Status
    st.markdown(f"""
    <div class="{status_class}">
        <h1 style="margin:0; font-size: 2.5rem;">{status_title}</h1>
        <p style="font-size: 1.1rem; opacity: 0.9; margin-top: 8px;"><b>{summary_msg}</b></p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 📋 Top 3 Azioni Operative del Giorno")
    
    for time_tag, title_act, desc_act in actions:
        st.markdown(f"""
        <div class="action-box">
            <span style="color: #e11d48; font-weight: bold; font-family: monospace;">{time_tag}</span> — <b style="color: #ffffff;">{title_act}</b>
            <p style="margin: 4px 0 0 0; font-size: 0.85rem; color: #94a3b8;">{desc_act}</p>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    st.markdown("### ⏱️ Quick Check-In Mattutino (5 secondi)")
    col_a, col_b = st.columns(2)
    with col_a:
        st.select_slider("Percezione Qualità Sonno:", options=["1 - Pessimo", "2 - Scarso", "3 - Medio", "4 - Buono", "5 - Ottimo"], value="4 - Buono")
    with col_b:
        st.slider("Dolore Cervicale al Risveglio (0-10):", 0, 10, default_neck)
    st.button("✅ Invia Check-In a Staff Medico", use_container_width=True)

# -----------------------------------------------------------------------------
# INTERFACE 2: 🖥️ VISTA STAFF (PADDOCK DASHBOARD)
# -----------------------------------------------------------------------------
else:
    st.title("🖥️ F1 Paddock Dashboard — Medical & Telemetry Suite")
    st.caption("Analisi Chirurgica degli 8 Domini, Timeline di Volo e Analytics Multi-Giorno")
    
    tab1, tab2, tab3 = st.tabs(["✈️ Flight Timeline & Circadiano", "📊 Telemetria 8 Domini & DSS", "📈 Analytics Multi-Giorno (14gg)"])
    
    with tab1:
        st.subheader("Pianificatore Timeline Volo & Adattamento Circadiano")
        c1, c2, c3 = st.columns(3)
        c1.text_input("Partenza:", "Milano MXP (UTC+1)")
        c2.text_input("Destinazione:", "Tokyo NRT (UTC+9)")
        c3.time_input("Ora Decollo Locale:", pd.to_datetime("13:00").time())
        
        st.info(f"✈️ **CTSI V2 Travel Score**: {ctsi_v2:.1f} · Shift: +{default_tz}h (EAST 1.4x) · Adattamento Stimato: ~6-8 giorni")
        st.markdown("#### 🕒 Timeline Operativa In-Flight & Prime 24h")
        st.write("• **T-2h**: Idratazione pre-volo (500ml + sodio/potassio).")
        st.write("• **In Volo (Ora 3-7)**: Anchor Sleep Block (4.5h) con mascherina oscurante.")
        st.write("• **Atterraggio**: Esposizione a luce solare mattutina ed uscite all'aperto.")

    with tab2:
        st.subheader("Ispezione Telemetrica degli 8 Domini F1")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("CTSI V2", f"{ctsi_v2:.1f}")
        k2.metric("Effective HRV Z", f"{eff_hrv:+.2f}")
        k3.metric("PVT ΔRT", f"+{default_pvt}%")
        k4.metric("Dolore Cervicale", f"{default_neck}/10")
        
        st.markdown("---")
        st.markdown(f"**Stato Decisionale Attuale**: `{status_title}`")
        st.write(f"**Protocollo Prescritto**: {summary_msg}")

    with tab3:
        st.subheader("Trend Multi-Giorno: Suzuka ➔ Qatar (14 Giorni)")
        demo_df = pd.DataFrame({
            "Giorno": [f"Gg {i+1:02d}" for i in range(14)],
            "CTSI V2": [0.0, 9.8, 9.8, 9.8, 5.6, 2.8, 0.0, 7.2, 4.8, 2.4, 0.0, 0.0, 9.1, 3.6],
            "PVT ΔRT%": [-2, 6, 8, 5, 2, 9, -1, 4, 1, 7, 13, 19, 27, 7],
            "HRV Z-Score": [0.35, -0.65, -0.80, -0.55, -0.25, -0.52, 0.15, -0.45, -0.15, -0.72, -1.08, -1.42, -1.35, -0.78]
        })
        st.line_chart(demo_df.set_index("Giorno"))
        st.dataframe(demo_df, use_container_width=True)
