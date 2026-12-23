import streamlit as st
import pandas as pd
import numpy as np

# =============================================================================
# 1. CONFIGURAZIONE PAGINA STREAMLIT
# =============================================================================
st.set_page_config(
    page_title="F1 Recovery DSS V3.0 — Driver Readiness & Chronotype Suite",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS per styling Scuderia & Telemetria
st.markdown("""
<style>
    .main {
        background-color: #0b0e14;
        color: #e2e8f0;
    }
    .stApp {
        background-color: #0b0e14;
    }
    .hero-r0 {
        background-color: #131822;
        border: 2px solid #10b981;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 10px 25px rgba(16, 185, 129, 0.15);
    }
    .hero-r1 {
        background-color: #131822;
        border: 2px solid #f59e0b;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 10px 25px rgba(245, 158, 11, 0.15);
    }
    .hero-r2 {
        background-color: #131822;
        border: 2px solid #f97316;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 10px 25px rgba(249, 115, 22, 0.2);
    }
    .hero-r3 {
        background-color: #131822;
        border: 2px solid #ef4444;
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 10px 25px rgba(239, 68, 68, 0.25);
    }
    .chrono-card {
        background-color: #171d2b;
        border-left: 5px solid #3b82f6;
        border-radius: 12px;
        padding: 16px;
        margin-top: 10px;
        margin-bottom: 15px;
    }
    .protocol-box {
        background-color: #0b0e14;
        border: 1px solid #1e2636;
        border-radius: 12px;
        padding: 12px;
        margin-bottom: 8px;
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# 2. BASE DATI PROTOCOLLI & PRESET
# =============================================================================
PROTOCOLS_DB = {
    "R0": {
        "code": "R0 — GREEN",
        "priority": "NOMINAL",
        "subtitle": "Prontezza ottimale. Tutti i parametri fisiologici, cognitivi e biomeccanici sono in baseline.",
        "physio": "Routine standard di mantenimento: mobilità articolare leggera (15 min), idratazione isotonica basale e monitoraggio sonno notturno.",
        "schedule": "Nessuna restrizione. Via libera completa a sessioni in pista, lavoro al simulatore, allenamento palestra e impegni PR/Media.",
        "followup": "Check-in mattutino standard (HRV + Wellness questionnaire) prima dell'ingresso nel paddock."
    },
    "R1": {
        "code": "R1 — YELLOW",
        "priority": "ATTENZIONE / EARLY STRAIN",
        "subtitle": "Deviazione lieve o stress da viaggio/circadiano rilevato. Attivare contromisure preventive.",
        "physio": "Protocollo circadiano specifico per Cronotipo (Light exposure mirata / melatonina 0.5-3mg serale), 20-30 min di mobility cervicale/toracica assistita.",
        "schedule": "Ridurre volume/intensità HIIT in palestra (sostituire con recovery aerobico Zone 1-2). Mantenere pista e simulatore, ottimizzare finestra pre-sonno.",
        "followup": "Re-assessment HRV e qualità sonno al mattino seguente; verifica assenza di progressione del dolore cervicale."
    },
    "R2": {
        "code": "R2 — ORANGE",
        "priority": "STRESS MULTI-DOMINIO / HIGH LOAD",
        "subtitle": "Affaticamento neuromuscolare, termico o autonomico significativo. Ridurre immediatamente i carichi accessori.",
        "physio": "Crioterapia / Cold Water Immersion (CWI 10-12°C per 10 min), 40 min fisioterapia decompressiva cervicale/lombare, protocollo iper-idratante.",
        "schedule": "STOP immediato a simulatore e palestra ad alta intensità. Taglio del 50-70% degli impegni PR/Marketing. Tutela riposo tra sessioni.",
        "followup": "Rivalutazione obbligatoria pre-sessione successiva (test PVT cognitivo + ROM cervicale + check medico)."
    },
    "R3": {
        "code": "R3 — RED",
        "priority": "SAFETY VETO / CRITICAL STRAIN",
        "subtitle": "Soglia critica superata o veto medico strutturale/neurologico attivo. Rischio sicurezza in pista.",
        "physio": "Intervento medico-fisioterapico acuto dedicato, terapia antinfiammatoria mirata, isolamento da stimoli luminosi/acustici e riposo assoluto.",
        "schedule": "VETO IMMEDIATO guida in pista e simulatore. Cancellazione totale di ogni attività media/PR. Escalation a Chief Medical Officer e Team Principal.",
        "followup": "Clearance medica formale obbligatoria (test neurologico completo, PVT baseline, ROM funzionale >85%) prima del rientro in vettura."
    }
}

PRESETS = {
    "R0": {
        "gp": "Monza GP", "tz": 1, "dir": "WEST", "triple": 0, "flight": 2.0, "sessionTime": "AFTERNOON",
        "chronotype": "Intermediate (MEQ 52)",
        "sleepDur": 8.0, "sleepEff": 92, "sleepZSubj": 0.2, "sleepZAct": 0.1,
        "hrvZ": 0.30, "rhr": 46, "hrvValid": True,
        "sessionType": "RACE", "cockpitTemp": 26, "hrZone": 25, "rpe": 6, "sweat": 1.8,
        "gz": 2.5, "porpoising": 1, "gxy": 4.2, "kerbs": 8,
        "pvtRt": 1, "pvtLapses": 0,
        "neckPain": 0, "spinePain": 0, "romDrop": 0,
        "raceNum": 8, "prHours": 4
    },
    "R1": {
        "gp": "Suzuka GP (Arrival)", "tz": 7, "dir": "EAST", "triple": 1, "flight": 13.5, "sessionTime": "MORNING",
        "chronotype": "Evening-Type / Gufo (MEQ 36)",
        "sleepDur": 5.8, "sleepEff": 83, "sleepZSubj": 0.5, "sleepZAct": -1.2,
        "hrvZ": -0.75, "rhr": 53, "hrvValid": True,
        "sessionType": "FP1", "cockpitTemp": 24, "hrZone": 15, "rpe": 5, "sweat": 1.2,
        "gz": 2.6, "porpoising": 2, "gxy": 4.5, "kerbs": 6,
        "pvtRt": 6, "pvtLapses": 1,
        "neckPain": 1, "spinePain": 0, "romDrop": 4,
        "raceNum": 17, "prHours": 9
    },
    "R2": {
        "gp": "Lusail / Singapore GP", "tz": 2, "dir": "EAST", "triple": 2, "flight": 6.5, "sessionTime": "NIGHT",
        "chronotype": "Morning-Type / Allodola (MEQ 68)",
        "sleepDur": 6.4, "sleepEff": 81, "sleepZSubj": -0.9, "sleepZAct": -1.1,
        "hrvZ": -0.90, "rhr": 58, "hrvValid": True,
        "sessionType": "RACE", "cockpitTemp": 38, "hrZone": 54, "rpe": 9, "sweat": 3.6,
        "gz": 3.6, "porpoising": 7, "gxy": 5.1, "kerbs": 18,
        "pvtRt": 12, "pvtLapses": 2,
        "neckPain": 3, "spinePain": 3, "romDrop": 12,
        "raceNum": 19, "prHours": 7
    },
    "R3": {
        "gp": "Las Vegas -> Qatar -> Abu Dhabi", "tz": 9, "dir": "EAST", "triple": 3, "flight": 15.0, "sessionTime": "NIGHT",
        "chronotype": "Morning-Type / Allodola (MEQ 72)",
        "sleepDur": 4.8, "sleepEff": 72, "sleepZSubj": -1.8, "sleepZAct": -2.1,
        "hrvZ": -1.45, "rhr": 64, "hrvValid": True,
        "sessionType": "QUALY", "cockpitTemp": 34, "hrZone": 40, "rpe": 9, "sweat": 2.9,
        "gz": 4.5, "porpoising": 8, "gxy": 5.6, "kerbs": 26,
        "pvtRt": 24, "pvtLapses": 5,
        "neckPain": 6, "spinePain": 4, "romDrop": 25,
        "raceNum": 23, "prHours": 14
    }
}

# =============================================================================
# 3. MOTORE ALGORITMICO DSS V3.0 (INCLUSIONE CRONOTIPO HORNE-ÖSTBERG)
# =============================================================================
def evaluate_dss(raw):
    tz = float(raw.get('Timezones_Shift', 0))
    direction = str(raw.get('Direction', 'WEST')).upper()
    triple = int(raw.get('Triple_Header_Pos', 0))
    session_time = str(raw.get('Session_Time', 'AFTERNOON')).upper()
    chronotype = str(raw.get('Chronotype', 'Intermediate (MEQ 52)'))

    sleep_dur = float(raw.get('Sleep_Duration_h', 8.0))
    sleep_eff = float(raw.get('Actigraphy_Eff_pct', 90))
    sleep_z_subj = float(raw.get('Sleep_Z_Subj', 0.0))
    sleep_z_act = float(raw.get('Sleep_Z_Act', 0.0))

    hrv_z = float(raw.get('HRV_Z_Score', 0.0))
    rhr = int(raw.get('Resting_HR_bpm', 48))
    hrv_valid = bool(raw.get('HRV_Valid', True))

    cockpit_temp = float(raw.get('Cockpit_Temp_C', 25))
    hr_zone = float(raw.get('Time_Above_85_HRmax_min', 0))

    gz = float(raw.get('Gz_Max', 2.5))
    gxy = float(raw.get('Gy_Max', 4.0))
    kerbs = int(raw.get('Kerb_Impacts', 0))
    porpoising = int(raw.get('Porpoising_Idx', 0))

    pvt_rt = float(raw.get('PVT_Delta_RT_pct', 0))
    pvt_lapses = int(raw.get('PVT_Lapses', 0))

    neck_pain = int(raw.get('Neck_Pain_0_10', 0))
    spine_pain = int(raw.get('Spine_Pain_0_10', 0))
    rom_drop = float(raw.get('Neck_ROM_Drop_pct', 0))

    # --- CALCOLO OFFSET E PENALITÀ CRONOTIPO (Horne & Östberg 1976) ---
    chrono_mismatch_penalty = 0.0
    chrono_dir_factor = 1.0
    prc_light_window = "06:30 - 09:30 (Post-CBTmin standard)"
    melatonin_window = "22:30 - 23:00"

    if "Allodola" in chronotype or "Morning" in chronotype:
        # Larks (Mattutini): acrofase anticipata
        prc_light_window = "05:00 - 07:30 (Anticipata post-CBTmin)"
        melatonin_window = "21:00 - 21:45"
        chrono_dir_factor = 1.20 if direction == 'EAST' else 1.10
        if session_time == "NIGHT":
            chrono_mismatch_penalty += 1.8  # Incompatibilità notturna elevata
        elif session_time == "EVENING":
            chrono_mismatch_penalty += 0.8
    elif "Gufo" in chronotype or "Evening" in chronotype:
        # Owls (Serali): acrofase ritardata
        prc_light_window = "08:30 - 11:00 (Ritardata post-CBTmin)"
        melatonin_window = "00:30 - 01:15"
        chrono_dir_factor = 0.85 if direction == 'WEST' else 1.50
        if session_time == "MORNING":
            chrono_mismatch_penalty += 1.6  # Incompatibilità mattutina elevata
        elif session_time == "NIGHT":
            chrono_mismatch_penalty -= 0.5  # Vantaggio naturale serale
    else:
        # Intermedi
        chrono_dir_factor = 1.40 if direction == 'EAST' else 1.0

    # CTSI V2 ricalcolato con Cronotipo
    cong_weight = 1.3 if triple == 3 else (1.2 if triple == 2 else 1.0)
    ctsi_v2 = (abs(tz) * chrono_dir_factor * cong_weight) + chrono_mismatch_penalty

    sleep_div = abs(sleep_z_subj - sleep_z_act)
    congestion_active = (triple == 3 and ctsi_v2 > 5)
    effective_hrv_z = hrv_z * 1.25 if (congestion_active and hrv_z < 0) else hrv_z

    thermal_flag = (cockpit_temp > 35 and hr_zone > 45)
    pvt_thresh = 10.0 if thermal_flag else (12.0 if congestion_active else 15.0)

    gz_compressive = (gz * 1.5) + (porpoising * 0.8) + (kerbs * 0.15)
    gxy_muscular = gxy * 1.0

    flags, triggers = [], []
    if ctsi_v2 > 4 or (direction == 'EAST' and tz > 6):
        flags.append(f"CIRCADIAN STRAIN (CTSI V3 {ctsi_v2:.1f})")
    if chrono_mismatch_penalty > 1.0:
        flags.append(f"CRONOTIPO IN MISMATCH ({session_time} vs {chronotype})")
    if sleep_div > 1.5:
        flags.append(f"DIVERGENZA SONNO > 1.5")
    if congestion_active:
        flags.append("TRIPLE-HEADER MULTIPLIER ACTIVE")
    if thermal_flag:
        flags.append(f"THERMAL STRESS ({cockpit_temp}°C + {hr_zone}m >85%HR)")
    if gz_compressive > 11.0:
        flags.append(f"CERVICO-THORACIC STRESS ({gz_compressive:.1f})")

    # Albero Decisionale Top-Down
    r3_conds, r2_conds, r1_conds = [], [], []

    if neck_pain >= 5 or spine_pain >= 5 or rom_drop > 20 or (hrv_valid and effective_hrv_z < -1.5) or pvt_rt > 25:
        status_key = "R3"
        if neck_pain >= 5: r3_conds.append(f"Neck Pain {neck_pain}/10")
        if hrv_valid and effective_hrv_z < -1.5: r3_conds.append(f"Eff. HRV Z {effective_hrv_z:.2f}")
        if pvt_rt > 25: r3_conds.append(f"PVT ΔRT +{pvt_rt}%")
        triggers = r3_conds
    elif (hrv_valid and effective_hrv_z < -1.0) or pvt_rt > pvt_thresh or pvt_lapses >= 3 or neck_pain >= 3 or spine_pain >= 3 or gz_compressive > 11.0 or sleep_eff < 80:
        status_key = "R2"
        if hrv_valid and effective_hrv_z < -1.0: r2_conds.append(f"Eff. HRV Z {effective_hrv_z:.2f}")
        if pvt_rt > pvt_thresh: r2_conds.append(f"PVT ΔRT +{pvt_rt}% (>+{pvt_thresh:.0f}%)")
        triggers = r2_conds
    elif (hrv_valid and effective_hrv_z < -0.5) or ctsi_v2 > 4 or neck_pain >= 1 or sleep_div > 1.5 or sleep_dur < 6.0:
        status_key = "R1"
        if ctsi_v2 > 4: r1_conds.append(f"CTSI V3 {ctsi_v2:.1f}")
        if hrv_valid and effective_hrv_z < -0.5: r1_conds.append(f"Eff. HRV Z {effective_hrv_z:.2f}")
        triggers = r1_conds
    else:
        status_key = "R0"

    return {
        "status": status_key,
        "ctsi_v2": ctsi_v2,
        "effective_hrv_z": effective_hrv_z,
        "gz_compressive": gz_compressive,
        "pvt_thresh": pvt_thresh,
        "flags": flags,
        "triggers": triggers,
        "prc_light_window": prc_light_window,
        "melatonin_window": melatonin_window,
        "chrono_mismatch_penalty": chrono_mismatch_penalty
    }

# =============================================================================
# 4. INTERFACCIA UTENTE STREAMLIT (SIDEBAR & DASHBOARD)
# =============================================================================
st.title("🏎️ F1 Recovery DSS V3.0 — Driver Readiness & Chronotype Suite")
st.caption("Decision Support System per Scuderia F1 | Integrazione Horne & Östberg (1976), PRC Fotica e Telemetria Biomeccanica")

with st.sidebar:
    st.header("⚙️ Pannello di Controllo & Preset")
    selected_preset = st.radio("Carica Preset di Test:", ["Personalizzato", "R0 (Monza)", "R1 (Suzuka)", "R2 (Qatar)", "R3 (Vegas-Qatar-Abu Dhabi)"])

    if selected_preset != "Personalizzato":
        p_key = selected_preset.split()[0]
        p_data = PRESETS[p_key]
    else:
        p_data = PRESETS["R0"]

    st.subheader("1. Fuso Orario, Calendario & Cronotipo")
    gp_name = st.text_input("Nome GP / Trasferta:", value=p_data["gp"])
    tz_shift = st.number_input("Fuso Orario (ore):", min_value=0, max_value=12, value=p_data["tz"])
    direction = st.selectbox("Direzione Volo:", ["WEST", "EAST"], index=0 if p_data["dir"] == "WEST" else 1)
    triple_header = st.slider("Posizione nel Triple-Header:", 0, 3, p_data["triple"])
    session_time = st.selectbox("Orario Sessione Chiave:", ["MORNING", "AFTERNOON", "EVENING", "NIGHT"], index=2 if p_data.get("sessionTime")=="NIGHT" else 1)

    st.markdown("---")
    st.subheader("🧬 Profilazione Cronotipo Pilota (Horne & Östberg)")
    chronotype = st.selectbox(
        "Cronotipo Pilota (MEQ Score):",
        ["Morning-Type / Allodola (MEQ 59-86)", "Intermediate (MEQ 42-58)", "Evening-Type / Gufo (MEQ 16-41)"],
        index=0 if "Morning" in p_data.get("chronotype","") else (2 if "Evening" in p_data.get("chronotype","") else 1)
    )

    st.markdown("---")
    st.subheader("2. Architettura del Sonno & Autonomico (HRV)")
    sleep_dur = st.slider("Durata Sonno (ore):", 3.0, 10.0, float(p_data["sleepDur"]), 0.1)
    sleep_eff = st.slider("Efficienza Actigrafica (%):", 50, 100, int(p_data["sleepEff"]))
    sleep_z_subj = st.slider("Z-Score Sonno Soggettivo:", -3.0, 3.0, float(p_data["sleepZSubj"]), 0.1)
    sleep_z_act = st.slider("Z-Score Sonno Actigrafico:", -3.0, 3.0, float(p_data["sleepZAct"]), 0.1)
    hrv_z = st.slider("HRV rMSSD Z-Score:", -3.0, 3.0, float(p_data["hrvZ"]), 0.05)
    rhr = st.number_input("Frequenza Cardiaca a Riposo (bpm):", 35, 100, int(p_data["rhr"]))

    st.markdown("---")
    st.subheader("3. Telemetria Vettura & Biomeccanica")
    cockpit_temp = st.slider("Temperatura Cockpit (°C):", 18, 50, int(p_data["cockpitTemp"]))
    hr_zone = st.slider("Tempo >85% HRmax (min):", 0, 120, int(p_data["hrZone"]))
    gz_max = st.slider("Gz Max (Carico Cervicale):", 1.0, 6.0, float(p_data["gz"]), 0.1)
    porpoising = st.slider("Porpoising Index (1-10):", 0, 10, int(p_data["porpoising"]))
    kerbs = st.number_input("Impatto sui Cordoli (conteggio):", 0, 100, int(p_data["kerbs"]))

    st.markdown("---")
    st.subheader("4. Test PVT & Monitoraggio Spinale")
    pvt_rt = st.slider("PVT ΔRT (%) rispetto a baseline:", -10, 50, int(p_data["pvtRt"]))
    pvt_lapses = st.number_input("PVT Lapses (risposte lente):", 0, 10, int(p_data["pvtLapses"]))
    neck_pain = st.slider("Dolore Cervicale (0-10):", 0, 10, int(p_data["neckPain"]))
    spine_pain = st.slider("Dolore Spinale (0-10):", 0, 10, int(p_data["spinePain"]))
    rom_drop = st.slider("Perdita ROM Cervicale (%):", 0, 50, int(p_data["romDrop"]))

# Valutazione algoritmo
inputs = {
    "Timezones_Shift": tz_shift, "Direction": direction, "Triple_Header_Pos": triple_header, "Session_Time": session_time,
    "Chronotype": chronotype,
    "Sleep_Duration_h": sleep_dur, "Actigraphy_Eff_pct": sleep_eff, "Sleep_Z_Subj": sleep_z_subj, "Sleep_Z_Act": sleep_z_act,
    "HRV_Z_Score": hrv_z, "Resting_HR_bpm": rhr, "HRV_Valid": True,
    "Cockpit_Temp_C": cockpit_temp, "Time_Above_85_HRmax_min": hr_zone,
    "Gz_Max": gz_max, "Porpoising_Idx": porpoising, "Kerb_Impacts": kerbs, "Gy_Max": 4.5,
    "PVT_Delta_RT_pct": pvt_rt, "PVT_Lapses": pvt_lapses,
    "Neck_Pain_0_10": neck_pain, "Spine_Pain_0_10": spine_pain, "Neck_ROM_Drop_pct": rom_drop
}

res = evaluate_dss(inputs)
p_info = PROTOCOLS_DB[res["status"]]

# Visualizzazione Risultati
st.markdown(f'<div class="hero-{res["status"].lower()}">', unsafe_allow_html=True)
st.markdown(f"# STATUS DECISIONALE: {p_info['code']}")
st.markdown(f"### Priority: **{p_info['priority']}**")
st.markdown(f"*{p_info['subtitle']}*")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown("---")
col1, col2, col3, col4 = st.columns(4)
col1.metric("CTSI V3 Score", f"{res['ctsi_v2']:.1f}", delta="Inclusione Cronotipo")
col2.metric("HRV Effettivo Z-Score", f"{res['effective_hrv_z']:.2f}")
col3.metric("Carico Cervicale Gz", f"{res['gz_compressive']:.1f}")
col4.metric("Soglia Critica PVT", f"+{res['pvt_thresh']:.0f}%")

st.markdown("---")
# Scheda Cronotipo Personalizzata
st.markdown('<div class="chrono-card">', unsafe_allow_html=True)
st.markdown(f"### 🧬 Profilo Circadiano Pilota: **{chronotype}**")
c_col1, c_col2 = st.columns(2)
with c_col1:
    st.markdown(f"* **Finestra Esposizione Luce (PRC)**: `{res['prc_light_window']}`")
    st.markdown(f"* **Timing Melatonina (0.5-3mg)**: `{res['melatonin_window']}`")
with c_col2:
    st.markdown(f"* **Penalità Mismatch Sessione ({session_time})**: `+{res['chrono_mismatch_penalty']:.1f} CTSI`")
    if res['chrono_mismatch_penalty'] > 1.0:
        st.warning("⚠️ Mismatch tra orario della sessione e acrofase del pilota! Attivata schermatura fotica rinforzata.")
    else:
        st.success("✅ Orario sessione in linea con il picco di vigilanza del cronotipo.")
st.markdown('</div>', unsafe_allow_html=True)

st.subheader("📋 Protocollo Operativo Assegnato dallo Staff")
st.info(f"**Trattamento Fisioterapico & Recupero:** {p_info['physio']}")
st.warning(f"**Gestione Schedule & Carichi:** {p_info['schedule']}")
st.success(f"**Follow-up Obbligatorio:** {p_info['followup']}")

if res["flags"]:
    st.subheader("⚠️ Alert di Sistema Rilevati")
    for f in res["flags"]:
        st.error(f"• {f}")

st.markdown("---")
st.caption("DSS V3.0 sviluppato per la tesi di Master in Scienze e Tecniche del Recupero - Università di Trieste (Mattia Zauli)")
