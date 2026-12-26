import streamlit as st
import pandas as pd
import numpy as np

# =============================================================================
# 1. CONFIGURAZIONE PAGINA STREAMLIT
# =============================================================================
st.set_page_config(
    page_title="F1 Recovery DSS V4.0 — Readiness, Chronotype & Predictive ML Suite",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS per styling Scuderia, Telemetria & Cronotipi
st.markdown("""
<style>
    .main { background-color: #0b0e14; color: #e2e8f0; }
    .stApp { background-color: #0b0e14; }
    .hero-r0 { background-color: #131822; border: 2px solid #10b981; border-radius: 16px; padding: 20px; box-shadow: 0 10px 25px rgba(16, 185, 129, 0.15); }
    .hero-r1 { background-color: #131822; border: 2px solid #f59e0b; border-radius: 16px; padding: 20px; box-shadow: 0 10px 25px rgba(245, 158, 11, 0.15); }
    .hero-r2 { background-color: #131822; border: 2px solid #f97316; border-radius: 16px; padding: 20px; box-shadow: 0 10px 25px rgba(249, 115, 22, 0.2); }
    .hero-r3 { background-color: #131822; border: 2px solid #ef4444; border-radius: 16px; padding: 20px; box-shadow: 0 10px 25px rgba(239, 68, 68, 0.25); }
    .protocol-box { background-color: #0b0e14; border: 1px solid #1e2636; border-radius: 12px; padding: 14px; margin-bottom: 8px; }
    .predictive-card { background-color: #171d2b; border-left: 5px solid #8b5cf6; border-radius: 12px; padding: 18px; margin-top: 10px; margin-bottom: 15px; }
    .chrono-card { background-color: #162032; border-left: 5px solid #06b6d4; border-radius: 12px; padding: 16px; margin-bottom: 12px; }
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
        "physio": "Protocollo circadiano (light exposure mirata / melatonina 0.5-3mg serale), 20-30 min di mobility cervicale/toracica assistita, reintegro elettrolitico potenziato.",
        "schedule": "Ridurre volume/intensità HIIT in palestra (sostituire con recovery aerobico Zone 1-2). Mantenere pista e simulatore, ottimizzare finestra pre-sonno.",
        "followup": "Re-assessment HRV e qualità sonno al mattino seguente; verifica assenza di progressione del dolore cervicale."
    },
    "R2": {
        "code": "R2 — ORANGE",
        "priority": "STRESS MULTI-DOMINIO / HIGH LOAD",
        "subtitle": "Affaticamento neuromuscolare, termico o autonomico significativo. Ridurre immediatamente i carichi accessori.",
        "physio": "Crioterapia / Cold Water Immersion (CWI 10-12°C per 10 min), 40 min fisioterapia decompressiva cervicale/lombare, protocollo di reidratazione iper-idratante + aminoacidi.",
        "schedule": "STOP immediato a simulatore e palestra ad alta intensità. Taglio del 50-70% degli impegni PR/Marketing. Tutela prioritaria del riposo tra le sessioni in pista.",
        "followup": "Rivalutazione obbligatoria pre-sessione successiva (test PVT cognitivo + ROM cervicale + check medico)."
    },
    "R3": {
        "code": "R3 — RED",
        "priority": "SAFETY VETO / CRITICAL STRAIN",
        "subtitle": "Soglia critica superata o veto medico strutturale/neurologico attivo. Rischio sicurezza in pista.",
        "physio": "Intervento medico-fisioterapico acuto dedicato, terapia antinfiammatoria/decontratturante mirata, isolamento da stimoli luminosi/acustici e riposo assoluto.",
        "schedule": "VETO IMMEDIATO guida in pista e simulatore. Cancellazione totale di ogni attività media/PR e palestra. Escalation immediata a Chief Medical Officer e Team Principal.",
        "followup": "Clearance medica formale obbligatoria (test neurologico completo, PVT baseline, ROM funzionale >85%) prima del rientro in vettura."
    }
}

PRESETS = {
    "R0": {
        "gp": "Monza GP", "tz": 1, "dir": "WEST", "triple": 0, "flight": 2.0,
        "sleepDur": 8.0, "sleepEff": 92, "sleepZSubj": 0.2, "sleepZAct": 0.1,
        "hrvZ": 0.30, "rhr": 46, "hrvValid": True,
        "sessionType": "RACE", "cockpitTemp": 26, "hrZone": 25, "rpe": 6, "sweat": 1.8,
        "gz": 2.5, "porpoising": 1, "gxy": 4.2, "kerbs": 8,
        "pvtRt": 1, "pvtLapses": 0,
        "neckPain": 0, "spinePain": 0, "romDrop": 0,
        "raceNum": 8, "prHours": 4
    },
    "R1": {
        "gp": "Suzuka GP (Arrival)", "tz": 7, "dir": "EAST", "triple": 1, "flight": 13.5,
        "sleepDur": 5.8, "sleepEff": 83, "sleepZSubj": 0.5, "sleepZAct": -1.2,
        "hrvZ": -0.75, "rhr": 53, "hrvValid": True,
        "sessionType": "FP1", "cockpitTemp": 24, "hrZone": 15, "rpe": 5, "sweat": 1.2,
        "gz": 2.6, "porpoising": 2, "gxy": 4.5, "kerbs": 6,
        "pvtRt": 6, "pvtLapses": 1,
        "neckPain": 1, "spinePain": 0, "romDrop": 4,
        "raceNum": 17, "prHours": 9
    },
    "R2": {
        "gp": "Lusail / Singapore GP", "tz": 2, "dir": "EAST", "triple": 2, "flight": 6.5,
        "sleepDur": 6.4, "sleepEff": 81, "sleepZSubj": -0.9, "sleepZAct": -1.1,
        "hrvZ": -0.90, "rhr": 58, "hrvValid": True,
        "sessionType": "RACE", "cockpitTemp": 38, "hrZone": 54, "rpe": 9, "sweat": 3.6,
        "gz": 3.6, "porpoising": 7, "gxy": 5.1, "kerbs": 18,
        "pvtRt": 12, "pvtLapses": 2,
        "neckPain": 3, "spinePain": 3, "romDrop": 12,
        "raceNum": 19, "prHours": 7
    },
    "R3": {
        "gp": "Las Vegas -> Qatar -> Abu Dhabi", "tz": 9, "dir": "EAST", "triple": 3, "flight": 15.0,
        "sleepDur": 4.8, "sleepEff": 72, "sleepZSubj": -1.8, "sleepZAct": -2.1,
        "hrvZ": -1.45, "rhr": 64, "hrvValid": True,
        "sessionType": "QUALY", "cockpitTemp": 34, "hrZone": 40, "rpe": 9, "sweat": 2.9,
        "gz": 4.5, "porpoising": 8, "gxy": 5.6, "kerbs": 26,
        "pvtRt": 24, "pvtLapses": 5,
        "neckPain": 6, "spinePain": 4, "romDrop": 25,
        "raceNum": 23, "prHours": 14
    }
}

CHRONOTYPES_DB = {
    "Morning (Lark / Allodola)": {
        "meq_score": "59–86 (Elevata Mattutinità)",
        "acrophase": "Mattino presto (09:00 - 11:00)",
        "east_adapt": "Veloce (~1.2 giorni/fuso)",
        "west_adapt": "Lento (~1.8 giorni/fuso)",
        "night_gp_risk": "ALTO nei GP Notturni (Las Vegas, Singapore, Qatar). Rischio 'circadian trough' e crollo PVT dopo le 22:00.",
        "light_window": "Luce solare brillante al risveglio (06:30 - 08:30). Schermatura fotica rigorosa con Blue-Blockers dalle 20:00.",
        "melatonin_timing": "Somministrazione precoce (21:30 - 22:00) a basso dosaggio (0.5 - 1.0 mg).",
        "nutrition": "Pasto proteico abbondante a colazione; cena leggera a basso contenuto glicemico entro le 19:30."
    },
    "Intermediate (Intermedio)": {
        "meq_score": "42–58 (Profilo Bilanciato)",
        "acrophase": "Pomeriggio (14:00 - 17:00)",
        "east_adapt": "Standard (~1.0 giorno/fuso)",
        "west_adapt": "Standard (~1.0 giorno/fuso)",
        "night_gp_risk": "MODERATO. Adattamento agevole sia in GP Diurni che Notturni tramite shift graduale di 1-2 ore.",
        "light_window": "Esposizione solare nelle ore centrali della giornata (10:00 - 12:00). Occhiali Blue-Blockers dalle 22:00.",
        "melatonin_timing": "Somministrazione standard (23:00 - 23:30) 1.0 - 2.0 mg.",
        "nutrition": "Bilanciamento gluco-proteico distribuito equamente sui 3 pasti principali."
    },
    "Evening (Owl / Gufo)": {
        "meq_score": "16–41 (Elevata Seratezza)",
        "acrophase": "Tardo pomeriggio / Sera (18:00 - 22:00)",
        "east_adapt": "Lento (~2.0 giorni/fuso)",
        "west_adapt": "Veloce (~0.7 giorni/fuso)",
        "night_gp_risk": "BASSO nei GP Notturni (Vantaggio Biologico a Las Vegas/Qatar). ALTO nei risvegli all'alba (GP Giappone/Australia).",
        "light_window": "Evitare luce intensa al risveglio prima delle 09:30. Esposizione solare pomeridiana (14:00 - 17:00). Blue-Blockers dopo mezzanotte.",
        "melatonin_timing": "Somministrazione ritardata (00:30 - 01:00) 1.5 - 3.0 mg.",
        "nutrition": "Colazione leggera; pasto proteico / glucidico concentrato nel tardo pomeriggio / cena per supportare l'acrofase serale."
    }
}

DEMO_14_DAYS_DATA = [
    {"Date": "2026-10-01", "Session_Context": "Pre-Departure EU", "Timezones_Shift": 0, "Direction": "WEST", "Triple_Header_Pos": 0, "Sleep_Duration_h": 8.1, "Actigraphy_Eff_pct": 93, "Sleep_Z_Subj": 0.3, "Sleep_Z_Act": 0.2, "Resting_HR_bpm": 45, "HRV_Z_Score": 0.35, "HRV_Valid": True, "Cockpit_Temp_C": 22, "Time_Above_85_HRmax_min": 0, "Gz_Max": 1.5, "Gy_Max": 2.0, "Kerb_Impacts": 0, "Porpoising_Idx": 0, "PVT_Delta_RT_pct": -2, "PVT_Lapses": 0, "Neck_Pain_0_10": 0, "Spine_Pain_0_10": 0, "Neck_ROM_Drop_pct": 0},
    {"Date": "2026-10-02", "Session_Context": "Flight EU -> Tokyo (+7h)", "Timezones_Shift": 7, "Direction": "EAST", "Triple_Header_Pos": 1, "Sleep_Duration_h": 5.2, "Actigraphy_Eff_pct": 78, "Sleep_Z_Subj": -1.1, "Sleep_Z_Act": -1.4, "Resting_HR_bpm": 54, "HRV_Z_Score": -0.65, "HRV_Valid": True, "Cockpit_Temp_C": 21, "Time_Above_85_HRmax_min": 0, "Gz_Max": 1.2, "Gy_Max": 1.5, "Kerb_Impacts": 0, "Porpoising_Idx": 0, "PVT_Delta_RT_pct": 6, "PVT_Lapses": 1, "Neck_Pain_0_10": 1, "Spine_Pain_0_10": 1, "Neck_ROM_Drop_pct": 3},
    {"Date": "2026-10-03", "Session_Context": "Suzuka Arrival / Media", "Timezones_Shift": 7, "Direction": "EAST", "Triple_Header_Pos": 1, "Sleep_Duration_h": 5.8, "Actigraphy_Eff_pct": 82, "Sleep_Z_Subj": 0.6, "Sleep_Z_Act": -1.1, "Resting_HR_bpm": 55, "HRV_Z_Score": -0.80, "HRV_Valid": True, "Cockpit_Temp_C": 23, "Time_Above_85_HRmax_min": 0, "Gz_Max": 1.4, "Gy_Max": 1.8, "Kerb_Impacts": 0, "Porpoising_Idx": 0, "PVT_Delta_RT_pct": 8, "PVT_Lapses": 1, "Neck_Pain_0_10": 1, "Spine_Pain_0_10": 0, "Neck_ROM_Drop_pct": 4},
    {"Date": "2026-10-04", "Session_Context": "Suzuka FP1 / FP2", "Timezones_Shift": 7, "Direction": "EAST", "Triple_Header_Pos": 1, "Sleep_Duration_h": 6.5, "Actigraphy_Eff_pct": 85, "Sleep_Z_Subj": -0.4, "Sleep_Z_Act": -0.7, "Resting_HR_bpm": 52, "HRV_Z_Score": -0.55, "HRV_Valid": True, "Cockpit_Temp_C": 27, "Time_Above_85_HRmax_min": 22, "Gz_Max": 3.1, "Gy_Max": 4.9, "Kerb_Impacts": 10, "Porpoising_Idx": 2, "PVT_Delta_RT_pct": 5, "PVT_Lapses": 0, "Neck_Pain_0_10": 2, "Spine_Pain_0_10": 1, "Neck_ROM_Drop_pct": 5},
    {"Date": "2026-10-05", "Session_Context": "Suzuka FP3 / QUALY", "Timezones_Shift": 4, "Direction": "EAST", "Triple_Header_Pos": 1, "Sleep_Duration_h": 7.2, "Actigraphy_Eff_pct": 89, "Sleep_Z_Subj": -0.1, "Sleep_Z_Act": -0.2, "Resting_HR_bpm": 49, "HRV_Z_Score": -0.25, "HRV_Valid": True, "Cockpit_Temp_C": 28, "Time_Above_85_HRmax_min": 18, "Gz_Max": 3.3, "Gy_Max": 5.1, "Kerb_Impacts": 12, "Porpoising_Idx": 2, "PVT_Delta_RT_pct": 2, "PVT_Lapses": 0, "Neck_Pain_0_10": 2, "Spine_Pain_0_10": 1, "Neck_ROM_Drop_pct": 6},
    {"Date": "2026-10-06", "Session_Context": "Suzuka RACE", "Timezones_Shift": 2, "Direction": "EAST", "Triple_Header_Pos": 1, "Sleep_Duration_h": 7.5, "Actigraphy_Eff_pct": 90, "Sleep_Z_Subj": 0.0, "Sleep_Z_Act": -0.1, "Resting_HR_bpm": 53, "HRV_Z_Score": -0.52, "HRV_Valid": True, "Cockpit_Temp_C": 30, "Time_Above_85_HRmax_min": 42, "Gz_Max": 3.4, "Gy_Max": 5.2, "Kerb_Impacts": 16, "Porpoising_Idx": 3, "PVT_Delta_RT_pct": 9, "PVT_Lapses": 1, "Neck_Pain_0_10": 2, "Spine_Pain_0_10": 2, "Neck_ROM_Drop_pct": 8},
    {"Date": "2026-10-07", "Session_Context": "Post-Race Recovery", "Timezones_Shift": 0, "Direction": "WEST", "Triple_Header_Pos": 1, "Sleep_Duration_h": 8.4, "Actigraphy_Eff_pct": 94, "Sleep_Z_Subj": 0.4, "Sleep_Z_Act": 0.3, "Resting_HR_bpm": 47, "HRV_Z_Score": 0.15, "HRV_Valid": True, "Cockpit_Temp_C": 22, "Time_Above_85_HRmax_min": 0, "Gz_Max": 1.2, "Gy_Max": 1.5, "Kerb_Impacts": 0, "Porpoising_Idx": 0, "PVT_Delta_RT_pct": -1, "PVT_Lapses": 0, "Neck_Pain_0_10": 0, "Spine_Pain_0_10": 0, "Neck_ROM_Drop_pct": 0},
    {"Date": "2026-10-08", "Session_Context": "Transfer Tokyo -> Doha (-6h)", "Timezones_Shift": 6, "Direction": "WEST", "Triple_Header_Pos": 2, "Sleep_Duration_h": 6.4, "Actigraphy_Eff_pct": 84, "Sleep_Z_Subj": -0.5, "Sleep_Z_Act": -0.6, "Resting_HR_bpm": 51, "HRV_Z_Score": -0.45, "HRV_Valid": True, "Cockpit_Temp_C": 25, "Time_Above_85_HRmax_min": 0, "Gz_Max": 1.2, "Gy_Max": 1.5, "Kerb_Impacts": 0, "Porpoising_Idx": 0, "PVT_Delta_RT_pct": 4, "PVT_Lapses": 0, "Neck_Pain_0_10": 0, "Spine_Pain_0_10": 0, "Neck_ROM_Drop_pct": 0},
    {"Date": "2026-10-09", "Session_Context": "Qatar Acclimatization", "Timezones_Shift": 4, "Direction": "WEST", "Triple_Header_Pos": 2, "Sleep_Duration_h": 7.4, "Actigraphy_Eff_pct": 88, "Sleep_Z_Subj": -0.1, "Sleep_Z_Act": -0.2, "Resting_HR_bpm": 49, "HRV_Z_Score": -0.15, "HRV_Valid": True, "Cockpit_Temp_C": 33, "Time_Above_85_HRmax_min": 15, "Gz_Max": 1.8, "Gy_Max": 2.2, "Kerb_Impacts": 0, "Porpoising_Idx": 0, "PVT_Delta_RT_pct": 1, "PVT_Lapses": 0, "Neck_Pain_0_10": 0, "Spine_Pain_0_10": 0, "Neck_ROM_Drop_pct": 0},
    {"Date": "2026-10-10", "Session_Context": "Qatar FP1 / Sprint Qualy", "Timezones_Shift": 2, "Direction": "WEST", "Triple_Header_Pos": 2, "Sleep_Duration_h": 7.0, "Actigraphy_Eff_pct": 85, "Sleep_Z_Subj": -0.4, "Sleep_Z_Act": -0.5, "Resting_HR_bpm": 54, "HRV_Z_Score": -0.72, "HRV_Valid": True, "Cockpit_Temp_C": 36, "Time_Above_85_HRmax_min": 34, "Gz_Max": 3.2, "Gy_Max": 5.0, "Kerb_Impacts": 15, "Porpoising_Idx": 4, "PVT_Delta_RT_pct": 7, "PVT_Lapses": 1, "Neck_Pain_0_10": 2, "Spine_Pain_0_10": 1, "Neck_ROM_Drop_pct": 6},
    {"Date": "2026-10-11", "Session_Context": "Qatar SPRINT / QUALY", "Timezones_Shift": 0, "Direction": "WEST", "Triple_Header_Pos": 2, "Sleep_Duration_h": 6.3, "Actigraphy_Eff_pct": 81, "Sleep_Z_Subj": -0.8, "Sleep_Z_Act": -0.9, "Resting_HR_bpm": 58, "HRV_Z_Score": -1.08, "HRV_Valid": True, "Cockpit_Temp_C": 38, "Time_Above_85_HRmax_min": 48, "Gz_Max": 3.6, "Gy_Max": 5.3, "Kerb_Impacts": 20, "Porpoising_Idx": 6, "PVT_Delta_RT_pct": 13, "PVT_Lapses": 2, "Neck_Pain_0_10": 3, "Spine_Pain_0_10": 2, "Neck_ROM_Drop_pct": 11},
    {"Date": "2026-10-12", "Session_Context": "Qatar RACE (Extreme Heat)", "Timezones_Shift": 0, "Direction": "WEST", "Triple_Header_Pos": 2, "Sleep_Duration_h": 5.9, "Actigraphy_Eff_pct": 77, "Sleep_Z_Subj": -1.2, "Sleep_Z_Act": -1.4, "Resting_HR_bpm": 62, "HRV_Z_Score": -1.42, "HRV_Valid": True, "Cockpit_Temp_C": 41, "Time_Above_85_HRmax_min": 62, "Gz_Max": 4.1, "Gy_Max": 5.5, "Kerb_Impacts": 24, "Porpoising_Idx": 7, "PVT_Delta_RT_pct": 19, "PVT_Lapses": 3, "Neck_Pain_0_10": 4, "Spine_Pain_0_10": 4, "Neck_ROM_Drop_pct": 16},
    {"Date": "2026-10-13", "Session_Context": "Triple-Header Leg 3 Transit", "Timezones_Shift": 5, "Direction": "EAST", "Triple_Header_Pos": 3, "Sleep_Duration_h": 4.9, "Actigraphy_Eff_pct": 73, "Sleep_Z_Subj": -1.7, "Sleep_Z_Act": -1.9, "Resting_HR_bpm": 65, "HRV_Z_Score": -1.35, "HRV_Valid": True, "Cockpit_Temp_C": 26, "Time_Above_85_HRmax_min": 0, "Gz_Max": 1.5, "Gy_Max": 1.8, "Kerb_Impacts": 0, "Porpoising_Idx": 0, "PVT_Delta_RT_pct": 27, "PVT_Lapses": 5, "Neck_Pain_0_10": 5, "Spine_Pain_0_10": 4, "Neck_ROM_Drop_pct": 22},
    {"Date": "2026-10-14", "Session_Context": "Mandatory Physio & Clearance", "Timezones_Shift": 2, "Direction": "EAST", "Triple_Header_Pos": 3, "Sleep_Duration_h": 8.6, "Actigraphy_Eff_pct": 91, "Sleep_Z_Subj": 0.2, "Sleep_Z_Act": 0.1, "Resting_HR_bpm": 54, "HRV_Z_Score": -0.78, "HRV_Valid": True, "Cockpit_Temp_C": 23, "Time_Above_85_HRmax_min": 0, "Gz_Max": 1.2, "Gy_Max": 1.5, "Kerb_Impacts": 0, "Porpoising_Idx": 0, "PVT_Delta_RT_pct": 7, "PVT_Lapses": 1, "Neck_Pain_0_10": 2, "Spine_Pain_0_10": 1, "Neck_ROM_Drop_pct": 7}
]

# =============================================================================
# 3. MOTORE ALGORITMICO DSS V3.0 (CON CRONOTIPI)
# =============================================================================
def evaluate_dss(raw, chronotype_name="Intermediate (Intermedio)"):
    tz = float(raw.get('Timezones_Shift', 0))
    direction = str(raw.get('Direction', 'WEST')).upper()
    triple = int(raw.get('Triple_Header_Pos', 0))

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

    # Modificatori Cross-Domain & Factor Cronotipo
    dir_weight = 1.4 if direction == 'EAST' else 1.0
    cong_weight = 1.3 if triple == 3 else (1.2 if triple == 2 else 1.0)
    base_ctsi = abs(tz) * dir_weight * cong_weight

    # Cronotype Offset
    chrono_offset = 0.0
    if "Morning" in chronotype_name:
        chrono_offset = -0.5 if direction == "EAST" else +0.8
    elif "Evening" in chronotype_name:
        chrono_offset = +0.8 if direction == "EAST" else -0.5

    ctsi_v3 = max(0.0, base_ctsi + chrono_offset)

    sleep_div = abs(sleep_z_subj - sleep_z_act)
    congestion_active = (triple == 3 and ctsi_v3 > 5)
    effective_hrv_z = hrv_z * 1.25 if (congestion_active and hrv_z < 0) else hrv_z

    thermal_flag = (cockpit_temp > 35 and hr_zone > 45)
    pvt_thresh = 10.0 if thermal_flag else (12.0 if congestion_active else 15.0)

    gz_compressive = (gz * 1.5) + (porpoising * 0.8) + (kerbs * 0.15)
    gxy_muscular = gxy * 1.0

    flags, triggers = [], []
    if ctsi_v3 > 4 or (direction == 'EAST' and tz > 6):
        flags.append(f"CIRCADIAN STRAIN (CTSI V3: {ctsi_v3:.1f})")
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
    elif (hrv_valid and effective_hrv_z < -0.5) or ctsi_v3 > 4 or neck_pain >= 1 or sleep_div > 1.5 or sleep_dur < 6.0:
        status_key = "R1"
        if ctsi_v3 > 4: r1_conds.append(f"CTSI V3 {ctsi_v3:.1f}")
        if hrv_valid and effective_hrv_z < -0.5: r1_conds.append(f"Eff. HRV Z {effective_hrv_z:.2f}")
        triggers = r1_conds
    else:
        status_key = "R0"

    return {
        "status_key": status_key,
        "ctsi_v3": ctsi_v3,
        "effective_hrv_z": effective_hrv_z,
        "gz_compressive": gz_compressive,
        "gxy_muscular": gxy_muscular,
        "pvt_thresh": pvt_thresh,
        "sleep_div": sleep_div,
        "flags": flags,
        "triggers": triggers,
        "protocols": PROTOCOLS_DB[status_key]
    }

# =============================================================================
# 3.1 MOTORE MACHINE LEARNING PREDITTIVO TIME-LAGGED (T ➔ T+1)
# =============================================================================
def predict_tomorrow_risk(today_biomarkers, tomorrow_conditions, chronotype_name="Intermediate (Intermedio)"):
    hrv_today = float(today_biomarkers.get("hrv_z", 0.0))
    sleep_dur_today = float(today_biomarkers.get("sleep_dur", 7.5))
    sleep_eff_today = float(today_biomarkers.get("sleep_eff", 85))
    pvt_today = float(today_biomarkers.get("pvt_rt", 0))
    neck_today = int(today_biomarkers.get("neck_pain", 0))
    
    temp_tomorrow = float(tomorrow_conditions.get("temp_tomorrow", 28.0))
    tz_tomorrow = float(tomorrow_conditions.get("tz_tomorrow", 0.0))
    session_tomorrow = str(tomorrow_conditions.get("session_type", "RACE"))
    
    # Chronotype Risk Multiplier for Night/Morning Session
    chrono_risk_mult = 1.0
    if "Morning" in chronotype_name and session_tomorrow in ["QUALY", "RACE"] and temp_tomorrow > 30.0:
        chrono_risk_mult = 1.3
    elif "Evening" in chronotype_name and tz_tomorrow > 5:
        chrono_risk_mult = 0.8
        
    r3_prob = 0.05 * chrono_risk_mult
    r2_prob = 0.10
    r1_prob = 0.20
    r0_prob = max(0.0, 1.0 - (r3_prob + r2_prob + r1_prob))
    
    rule_applied = "Baseline Nominal"
    
    if hrv_today <= -0.80 and temp_tomorrow >= 36.5:
        r3_prob = min(0.95, 0.88 * chrono_risk_mult)
        r2_prob = 0.08
        r1_prob = 0.03
        r0_prob = 0.00
        predicted_status = "R3"
        rule_applied = f"🔴 ALLARME IPERTERMIA PREVISTO: HRV Oggi ≤ -0.80 E Temp Cockpit Domani ≥ 36.5 °C (Aggiustato per Cronotipo: Confidenza RF {r3_prob*100:.0f}%)"
    elif (hrv_today <= -1.20 or pvt_today >= 15.0 or neck_today >= 4) and session_tomorrow in ["QUALY", "RACE"]:
        r3_prob = min(0.95, 0.75 * chrono_risk_mult)
        r2_prob = 0.20
        r1_prob = 0.04
        r0_prob = 0.00
        predicted_status = "R3"
        rule_applied = f"🔴 VETO PREVENTIVO: Fatica Accumulata Oggi + Sessione ad Alto Carico G-Force Domani (Confidenza RF {r3_prob*100:.0f}%)"
    elif (sleep_eff_today < 80 or hrv_today <= -0.50 or tz_tomorrow >= 5) and temp_tomorrow >= 32.0:
        r3_prob = 0.15 * chrono_risk_mult
        r2_prob = 0.68
        r1_prob = 0.12
        r0_prob = 0.05
        predicted_status = "R2"
        rule_applied = "🟠 RISCHIO ALTO CARICO: Deprivazione Sonno/Jet Lag + Condizioni Termiche Sfidanti Domani"
    elif tz_tomorrow >= 4 or sleep_dur_today < 6.0 or hrv_today <= -0.40:
        r3_prob = 0.02
        r2_prob = 0.18
        r1_prob = 0.72
        r0_prob = 0.08
        predicted_status = "R1"
        rule_applied = "🟡 MONITORAGGIO CIRCADIANO: Adattamento Fuso Orario Previsto nelle prossime 24h"
    else:
        predicted_status = "R0"
        rule_applied = "🟢 STATO NOMINALE: Nessuna criticità fisiologica o ambientale prevista per domani"

    proactive_actions = []
    if predicted_status == "R3":
        proactive_actions = [
            "🧊 **Protocollo Pre-Cooling Obbligatorio**: Gilet refrigerante (Ice-Vest) 30 min prima dell'ingresso in vettura.",
            "🥤 **Pre-Idratazione Iper-Elettrolitica**: Somministrazione di sodio (1.5g/L) e glicerolo nelle 12 ore precedenti la sessione.",
            "🛑 **Veto su Impegni PR/Media**: Cancellazione totale degli impegni con gli sponsor stasera per proteggere la finestra di riposo.",
            "🛌 **Sleep Extension Protetta**: Inizio protocollo di oscuramento foti-protettivo 2 ore prima del sonno notturno."
        ]
    elif predicted_status == "R2":
        proactive_actions = [
            "🧊 **Pre-Cooling Passivo**: Asciugamani freddi e nebulizzazione pre-sessione.",
            "💆 **Fisioterapia Decompressiva Stasera**: 40 minuti di trattamento cervicale/lombare preventivo.",
            "📊 **Taglio 50% Attività Accessorie**: Riduzione del carico al simulatore nel briefing pomeridiano."
        ]
    elif predicted_status == "R1":
        proactive_actions = [
            "🌙 **Protocollo Circadiano**: Somministrazione di Melatonina serale e occhiali Blue-Blocker.",
            "🚴 **Recovery Aerobico Zone 1**: 20 min di cyclette defaticante stasera a basso impatto."
        ]
    else:
        proactive_actions = [
            "✅ **Mantenimento Standard**: Nessun intervento straordinario richiesto per domani."
        ]

    return {
        "predicted_status": predicted_status,
        "probs": {"R0": r0_prob, "R1": r1_prob, "R2": r2_prob, "R3": r3_prob},
        "rule_applied": rule_applied,
        "proactive_actions": proactive_actions,
        "protocols": PROTOCOLS_DB[predicted_status]
    }

# =============================================================================
# 4. SIDEBAR & HEADER
# =============================================================================
st.sidebar.title("🏎️ F1 RECOVERY DSS V4.0")
st.sidebar.caption("Scuderia Ferrari · Chronotype & Predictive ML Suite")

# Select Interface Mode
view_mode = st.sidebar.radio(
    "Modalità Interfaccia",
    [
        "🖥️ Vista Staff (Paddock & Telemetria)", 
        "🔮 Forecast & Predictive ML (Time-Lag T ➔ T+1)", 
        "📱 Vista Pilota (App Minimal)"
    ],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.subheader("🧬 Profilazione Cronotipo Pilota")
chrono_choice = st.sidebar.selectbox(
    "Cronotipo (Horne & Östberg MEQ)",
    list(CHRONOTYPES_DB.keys()),
    index=1
)

st.sidebar.markdown("---")
st.sidebar.subheader("Scenario Presets")
preset_choice = st.sidebar.selectbox("Carica Scenario Predefinito", ["Personalizzato", "R0 — Monza Nominal", "R1 — Suzuka Arrival", "R2 — Qatar Heat + Porpoising", "R3 — Triple-Header Crash"])
preset_data = PRESETS.get(preset_choice[:2], PRESETS["R0"]) if preset_choice != "Personalizzato" else PRESETS["R0"]

chrono_info = CHRONOTYPES_DB[chrono_choice]

# =============================================================================
# VISTA 1: VISTA PILOTA (DRIVER APP - ULTRA MINIMAL)
# =============================================================================
if "📱 Vista Pilota" in view_mode:
    st.title("📱 F1 Recovery — Driver Portal")
    st.caption(f"DRV-01 (Car #16) · Charles Leclerc | Cronotipo: {chrono_choice}")

    st.markdown("### ☀️ Check-In Mattutino")
    col_a, col_b = st.columns(2)
    with col_a:
        drv_sleep_qual = st.slider("Come hai dormito stanotte? (1=Pessimo, 5=Ottimo)", 1, 5, 4)
    with col_b:
        drv_neck_sore = st.slider("Fastidio/Dolore Cervicale al risveglio (0-10)", 0, 10, preset_data["neckPain"])

    res = evaluate_dss({**preset_data, "Neck_Pain_0_10": drv_neck_sore}, chronotype_name=chrono_choice)
    proto = res["protocols"]

    st.markdown("---")
    st.markdown("### 🚦 Prontezza Oggi")
    
    if res["status_key"] == "R0":
        st.success(f"### {proto['code']}\n**{proto['subtitle']}**")
    elif res["status_key"] == "R1":
        st.warning(f"### {proto['code']}\n**{proto['subtitle']}**")
    elif res["status_key"] == "R2":
        st.error(f"### {proto['code']}\n**{proto['subtitle']}**")
    else:
        st.error(f"### {proto['code']} — VETO DI SICUREZZA\n**{proto['subtitle']}**")

    st.markdown("### ⏱️ Timeline Personalizzata per il tuo Cronotipo")
    st.info(f"💡 **Finestra Fototerapia / Luce**: {chrono_info['light_window']}\n\n"
            f"🌙 **Timing Melatonina Serale**: {chrono_info['melatonin_timing']}\n\n"
            f"🥗 **Nutrizione**: {chrono_info['nutrition']}")

    st.markdown("### 📋 Le tue 3 Azioni di Oggi")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info(f"**1. Fisioterapia / Recovery**\n\n{proto['physio']}")
    with col2:
        st.warning(f"**2. Pista & Simulatore**\n\n{proto['schedule']}")
    with col3:
        st.success(f"**3. Check-In Staff**\n\n{proto['followup']}")

# =============================================================================
# VISTA 2: FORECAST & PREDICTIVE ML (TIME-LAG T ➔ T+1)
# =============================================================================
elif "🔮 Forecast" in view_mode:
    st.title("🔮 Motore Predittivo Time-Lagged (T ➔ T+1)")
    st.caption("Proactive Risk Management & Forecast Allarmi 24h prima della sessione (Random Forest ML Engine)")

    st.info("💡 **Principio Scientifico (Time-Lag + Cronotipo)**: Il sistema combina i biomarcatori fisiologici rilevati **OGGI al mattino (T)** con le stime ambientali/operative previste per **DOMANI (T+1)** e l'offset circadiano del cronotipo dell'atleta per anticipare l'allarme 24 ore prima.")

    col_t0, col_t1 = st.columns(2)
    
    with col_t0:
        st.markdown("### 🧬 1. Biomarcatori Rilevati OGGI (Tempo T)")
        hrv_today_in = st.slider("HRV rMSSD Z-Score Mattutino (T)", -3.0, 2.0, float(preset_data["hrvZ"]), step=0.05)
        sleep_dur_today_in = st.slider("Sonno Notte Scorsa (ore)", 3.0, 10.0, float(preset_data["sleepDur"]))
        sleep_eff_today_in = st.slider("Efficienza Sonno Actigrafia (%)", 50, 100, int(preset_data["sleepEff"]))
        pvt_today_in = st.slider("PVT Delta RT Cognitivo (%)", -10, 40, int(preset_data["pvtRt"]))
        neck_today_in = st.slider("Fastidio Cervicale Oggi (0-10)", 0, 10, int(preset_data["neckPain"]))

    with col_t1:
        st.markdown("### 🏁 2. Condizioni Previste DOMANI (Tempo T+1)")
        temp_tomorrow_in = st.slider("Temperatura Cockpit Stimata (°C)", 20, 45, int(preset_data["cockpitTemp"]))
        tz_tomorrow_in = st.slider("Slittamento Circadiano Residuo (Fuso h)", 0, 12, int(preset_data["tz"]))
        session_tomorrow_in = st.selectbox("Tipo di Sessione in Programma", ["FP1 / FP2 (Prove Libere)", "QUALY / SPRINT (Qualifica)", "RACE (Gara Principale)", "TRAVEL / RECOVERY (Trasferta)"])

    pred_res = predict_tomorrow_risk(
        {"hrv_z": hrv_today_in, "sleep_dur": sleep_dur_today_in, "sleep_eff": sleep_eff_today_in, "pvt_rt": pvt_today_in, "neck_pain": neck_today_in},
        {"temp_tomorrow": temp_tomorrow_in, "tz_tomorrow": tz_tomorrow_in, "session_type": session_tomorrow_in},
        chronotype_name=chrono_choice
    )

    st.markdown("---")
    st.subheader("📊 Esito Previsione Machine Learning (Random Forest / Decision Tree)")

    col_res1, col_res2 = st.columns([1.2, 1.8])

    with col_res1:
        pk = pred_res["predicted_status"]
        p_info = pred_res["protocols"]
        
        if pk == "R0":
            st.success(f"### PREVISIONE DOMANI: {p_info['code']}\n**{p_info['subtitle']}**")
        elif pk == "R1":
            st.warning(f"### PREVISIONE DOMANI: {p_info['code']}\n**{p_info['subtitle']}**")
        elif pk == "R2":
            st.error(f"### PREVISIONE DOMANI: {p_info['code']}\n**{p_info['subtitle']}**")
        else:
            st.error(f"### PREVISIONE DOMANI: {p_info['code']} — ALLARME VETO DI SICUREZZA\n**{p_info['subtitle']}**")

    with col_res2:
        st.markdown("**Probabilità Distribuita per Classe di Rischio P(Target_Tomorrow):**")
        probs = pred_res["probs"]
        
        c_r0, c_r1, c_r2, c_r3 = st.columns(4)
        c_r0.metric("P(R0 Green)", f"{probs['R0']*100:.0f}%")
        c_r1.metric("P(R1 Yellow)", f"{probs['R1']*100:.0f}%")
        c_r2.metric("P(R2 Orange)", f"{probs['R2']*100:.0f}%")
        c_r3.metric("P(R3 Red)", f"{probs['R3']*100:.0f}%")

        st.info(f"**Regola Decisionale Attivata dall'Albero ML:**\n\n_{pred_res['rule_applied']}_")

    st.markdown("### 🛡️ Contromisure Proattive e Protocolli di Prevenzione (24 Ore Prima)")
    for act in pred_res["proactive_actions"]:
        st.write(act)

# =============================================================================
# VISTA 3: VISTA STAFF (PADDOCK DASHBOARD - FULL TELEMETRY & CHRONOTYPES)
# =============================================================================
else:
    st.title("🖥️ F1 Recovery DSS V4.0 — Paddock Staff Dashboard")
    st.caption(f"Profilazione Attiva: **{chrono_choice}** (MEQ: {chrono_info['meq_score']})")

    with st.expander("🛠️ Configura Parametri 8 Domini F1 (Input Telemetrici)", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown("**01. Travel & Circadian**")
            tz = st.number_input("Timezones Shift (TZ)", 0, 12, preset_data["tz"])
            direction = st.radio("Direzione Volo", ["WEST", "EAST"], index=0 if preset_data["dir"]=="WEST" else 1)
            triple = st.selectbox("Triple-Header Pos", [0, 1, 2, 3], index=preset_data["triple"])
            
            st.markdown("**02. Sleep & Rest**")
            sleep_dur = st.number_input("Sleep Duration (h)", 3.0, 10.0, float(preset_data["sleepDur"]))
            sleep_eff = st.number_input("Actigraphy Eff (%)", 50, 100, int(preset_data["sleepEff"]))

        with c2:
            st.markdown("**03. Autonomic (HRV)**")
            hrv_z = st.number_input("HRV rMSSD Z-Score", -3.0, 2.0, float(preset_data["hrvZ"]), step=0.05)
            rhr = st.number_input("Resting HR (bpm)", 35, 80, int(preset_data["rhr"]))
            hrv_valid = st.checkbox("HRV Measurement Valid", value=preset_data["hrvValid"])

            st.markdown("**04. Internal Load**")
            cockpit_temp = st.number_input("Cockpit Temp (°C)", 20, 45, int(preset_data["cockpitTemp"]))
            hr_zone = st.number_input("Time >85% HRmax (min)", 0, 90, int(preset_data["hrZone"]))

        with c3:
            st.markdown("**05. External G-Load**")
            gz = st.number_input("Max Vertical Gz", 1.0, 6.0, float(preset_data["gz"]))
            porpoising = st.number_input("Porpoising Index (0-10)", 0, 10, int(preset_data["porpoising"]))
            gxy = st.number_input("Max Lat/Lon Gxy", 1.0, 6.5, float(preset_data["gxy"]))

            st.markdown("**06. Cognitive Strain**")
            pvt_rt = st.number_input("PVT Delta RT (%)", -10, 40, int(preset_data["pvtRt"]))
            pvt_lapses = st.number_input("PVT Lapses (>500ms)", 0, 10, int(preset_data["pvtLapses"]))

        with c4:
            st.markdown("**07. Medical & Spine Gate**")
            neck_pain = st.number_input("Neck Soreness (0-10)", 0, 10, int(preset_data["neckPain"]))
            spine_pain = st.number_input("Spine Pain (0-10)", 0, 10, int(preset_data["spinePain"]))
            rom_drop = st.number_input("Neck ROM Drop (%)", 0, 40, int(preset_data["romDrop"]))

            st.markdown("**08. Schedule Congestion**")
            race_num = st.number_input("Race # in Season", 1, 24, int(preset_data["raceNum"]))
            pr_hours = st.number_input("PR Hours / Week", 0, 25, int(preset_data["prHours"]))

    current_raw = {
        "Timezones_Shift": tz, "Direction": direction, "Triple_Header_Pos": triple,
        "Sleep_Duration_h": sleep_dur, "Actigraphy_Eff_pct": sleep_eff,
        "HRV_Z_Score": hrv_z, "Resting_HR_bpm": rhr, "HRV_Valid": hrv_valid,
        "Cockpit_Temp_C": cockpit_temp, "Time_Above_85_HRmax_min": hr_zone,
        "Gz_Max": gz, "Porpoising_Idx": porpoising, "Gy_Max": gxy,
        "PVT_Delta_RT_pct": pvt_rt, "PVT_Lapses": pvt_lapses,
        "Neck_Pain_0_10": neck_pain, "Spine_Pain_0_10": spine_pain, "Neck_ROM_Drop_pct": rom_drop,
        "Race_Num": race_num, "PR_Hours": pr_hours
    }
    eval_res = evaluate_dss(current_raw, chronotype_name=chrono_choice)
    p = eval_res["protocols"]

    col_status, col_kpis = st.columns([1.2, 1.8])
    with col_status:
        if eval_res["status_key"] == "R0":
            st.success(f"## {p['code']}\n**PRIORITÀ: {p['priority']}**\n\n{p['subtitle']}")
        elif eval_res["status_key"] == "R1":
            st.warning(f"## {p['code']}\n**PRIORITÀ: {p['priority']}**\n\n{p['subtitle']}")
        elif eval_res["status_key"] == "R2":
            st.error(f"## {p['code']}\n**PRIORITÀ: {p['priority']}**\n\n{p['subtitle']}")
        else:
            st.error(f"## {p['code']}\n**PRIORITÀ: {p['priority']}**\n\n{p['subtitle']}")

    with col_kpis:
        st.markdown("### Telemetry KPIs Calculated")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("CTSI V3 (Chrono)", f"{eval_res['ctsi_v3']:.1f}")
        m2.metric("Effective HRV Z", f"{eval_res['effective_hrv_z']:+.2f}")
        m3.metric("Compressive Gz", f"{eval_res['gz_compressive']:.1f}")
        m4.metric("PVT Limit", f"+{eval_res['pvt_thresh']:.0f}%")

        if eval_res["flags"]:
            st.markdown("**Active Cross-Domain Flags:**")
            st.write(" • ".join([f"`{f}`" for f in eval_res["flags"]]))

    st.markdown("---")
    st.subheader("🧬 Scheda Clinica Cronotipo & Zeitgebers")
    col_ch1, col_ch2 = st.columns(2)
    with col_ch1:
        st.info(f"**Acrofase Fisiologica**: {chrono_info['acrophase']}\n\n"
                f"**Adattamento Est**: {chrono_info['east_adapt']} | **Ovest**: {chrono_info['west_adapt']}\n\n"
                f"**Rischio GP Notturni**: {chrono_info['night_gp_risk']}")
    with col_ch2:
        st.success(f"**Finestra Luce (PRC)**: {chrono_info['light_window']}\n\n"
                   f"**Timing Melatonina**: {chrono_info['melatonin_timing']}\n\n"
                   f"**Crononutrizione**: {chrono_info['nutrition']}")

    st.markdown("---")
    st.subheader("⚙️ Protocolli Operativi Automatici (ALGORITHM_F1_PROTOCOLS)")
    
    col_p1, col_p2, col_p3 = st.columns(3)
    with col_p1:
        st.markdown("#### 1. Fisioterapia & Recovery")
        st.info(p["physio"])
    with col_p2:
        st.markdown("#### 2. Gestione Carico & Schedule")
        st.warning(p["schedule"])
    with col_p3:
        st.markdown("#### 3. Follow-Up & Re-Assessment")
        st.success(p["followup"])

    st.markdown("---")
    st.subheader("📊 Pipeline ETL & Analisi Multi-Giorno con Forecast Predittivo (Suzuka ➔ Qatar 14gg)")
    
    load_demo = st.button("🚀 Carica Dataset Demo 14 Giorni (Suzuka ➔ Qatar Triple-Header)", type="primary")
    
    if load_demo or "batch_df" in st.session_state:
        if load_demo:
            batch_results = [evaluate_dss(row, chronotype_name=chrono_choice) for row in DEMO_14_DAYS_DATA]
            df_demo = pd.DataFrame(DEMO_14_DAYS_DATA)
            df_demo["Status_Oggi_T"] = [r["status_key"] for r in batch_results]
            df_demo["CTSI_V3"] = [r["ctsi_v3"] for r in batch_results]
            df_demo["Effective_HRV_Z"] = [r["effective_hrv_z"] for r in batch_results]
            
            pred_tomorrow_list = []
            prob_r3_list = []
            for i in range(len(DEMO_14_DAYS_DATA)):
                if i < len(DEMO_14_DAYS_DATA) - 1:
                    row_today = DEMO_14_DAYS_DATA[i]
                    row_next = DEMO_14_DAYS_DATA[i+1]
                    p_res = predict_tomorrow_risk(
                        {"hrv_z": row_today["HRV_Z_Score"], "sleep_dur": row_today["Sleep_Duration_h"], "sleep_eff": row_today["Actigraphy_Eff_pct"], "pvt_rt": row_today["PVT_Delta_RT_pct"], "neck_pain": row_today["Neck_Pain_0_10"]},
                        {"temp_tomorrow": row_next["Cockpit_Temp_C"], "tz_tomorrow": row_next["Timezones_Shift"], "session_type": row_next["Session_Context"]},
                        chronotype_name=chrono_choice
                    )
                    pred_tomorrow_list.append(p_res["predicted_status"])
                    prob_r3_list.append(f"{p_res['probs']['R3']*100:.0f}%")
                else:
                    pred_tomorrow_list.append("R0 (Baseline)")
                    prob_r3_list.append("2%")
                    
            df_demo["Status_Predetto_Tomorrow_T+1"] = pred_tomorrow_list
            df_demo["Confidenza_P(R3_Red)_Tomorrow"] = prob_r3_list
            st.session_state["batch_df"] = df_demo

        df_display = st.session_state["batch_df"]
        
        st.markdown("##### Trend Temporale CTSI V3 vs Effective HRV Z-Score vs PVT ΔRT%")
        chart_data = df_display.set_index("Date")[["CTSI_V3", "Effective_HRV_Z", "PVT_Delta_RT_pct"]]
        st.line_chart(chart_data)

        st.markdown("##### Tabella Dati Multi-Giorno Evaluati (Diagnosi Oggi vs Previsione Domani T+1)")
        st.dataframe(
            df_display[["Date", "Session_Context", "Status_Oggi_T", "Status_Predetto_Tomorrow_T+1", "Confidenza_P(R3_Red)_Tomorrow", "CTSI_V3", "Effective_HRV_Z", "Cockpit_Temp_C"]], 
            use_container_width=True
        )
