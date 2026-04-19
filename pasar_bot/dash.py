import streamlit as st
import numpy as np
import pandas as pd
import io

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Fintech Strategy Dashboard", layout="wide")

# --- DATOS REALES ARGENTINA ---
stats_argentina = {
    "Feb 2026": {
        "pen": {"val": 34.5, "target": 40.0}, "ret": {"val": 40.2, "target": 41.0},
        "lend": {"val": 6.2, "target": 3.2}, "cash": {"val": 5.3, "target": 6.5},
        "avg_bal": {"val": 2.01, "target": 3.1}, "card_succ": {"val": 83.5, "target": 96.0},
        "util_succ": {"val": 98.2, "target": 100.0}, "ces": {"val": 8680.50, "target": 10200.0},
        "nps": {"val": 29.15, "target": 52.0}, "ctr": {"val": 44.20, "target": 46.0},
        "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100},
        "wallet_tpv": {"val": 13.2, "target": 16.0}, "wallet_mau": {"val": 8.8, "target": 10.5},
        "precard_tpv": {"val": 4.1, "target": 5.5}, "precard_tpn": {"val": 16.2, "target": 21.0},
        "utility_tpv": {"val": 1.4, "target": 2.2}, "utility_tpn": {"val": 5.1, "target": 6.5},
        "coll_vendors": {"val": 1.5, "target": 2.2}, "coll_tpn": {"val": 44.5, "target": 52.0},
        "coll_tpv": {"val": 2.6, "target": 3.2}, "coll_ratio": {"val": 12.8, "target": 16.0},
        "coll_inc_loan": {"val": 1.6, "target": 2.2}, "coll_succ": {"val": 97.2, "target": 99.0},
        "coll_act_dev": {"val": 84.5, "target": 92.0}, "coll_cbk": {"val": 0.018, "target": 0.05},
        "coll_csat": {"val": 4.7, "target": 4.9}, "coll_ttft": {"val": 2.8, "target": 1.8},
        "coll_take": {"val": 2.3, "target": 2.7}, "vl_pen": {"val": 15.2, "target": 19.0},
        "vl_port": {"val": 4.5, "target": 5.5}, "vl_def": {"val": 4.8, "target": 3.8},
        "vl_take": {"val": 84.0, "target": 87.0}, "vl_adop": {"val": 19.5, "target": 27.0},
        "vl_sim": {"val": 51.0, "target": 63.0}, "vl_cvr": {"val": 12.0, "target": 16.0},
        "vl_ctr": {"val": 2.0, "target": 2.7}, "ap_pen": {"val": 24.0, "target": 32.0},
        "ap_orig": {"val": 2.4, "target": 3.2}, "ap_rep": {"val": 71.0, "target": 78.0},
        "ap_csat": {"val": 4.9, "target": 5.0}, "ap_cvr": {"val": 14.5, "target": 19.0},
        "ap_ctr": {"val": 1.4, "target": 2.2}, "rl_pen": {"val": 7.8, "target": 11.0},
        "rl_port": {"val": 0.45, "target": 0.65}, "rl_def": {"val": 2.9, "target": 2.3},
        "rl_total": {"val": 27.0, "target": 37.0}, "rl_moto": {"val": 155.0, "target": 210.0},
        "rl_csat": {"val": 4.8, "target": 5.0}, "rl_cvr": {"val": 10.0, "target": 13.0}
    },
    "Ene 2026": {
        "pen": {"val": 33.0, "target": 39.0}, "ret": {"val": 39.4, "target": 40.0},
        "lend": {"val": 5.7, "target": 3.0}, "cash": {"val": 5.0, "target": 6.0},
        "avg_bal": {"val": 1.86, "target": 2.9}, "card_succ": {"val": 82.1, "target": 95.0},
        "util_succ": {"val": 97.6, "target": 100.0}, "ces": {"val": 8579.97, "target": 10000.0},
        "nps": {"val": 27.32, "target": 50.0}, "ctr": {"val": 42.57, "target": 45.0},
        "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100},
        "wallet_tpv": {"val": 12.5, "target": 15.0}, "wallet_mau": {"val": 8.2, "target": 10.0},
        "precard_tpv": {"val": 3.8, "target": 5.0}, "precard_tpn": {"val": 15.5, "target": 20.0},
        "utility_tpv": {"val": 1.2, "target": 2.0}, "utility_tpn": {"val": 4.8, "target": 6.0},
        "coll_vendors": {"val": 1.4, "target": 2.0}, "coll_tpn": {"val": 42.0, "target": 50.0},
        "coll_tpv": {"val": 2.4, "target": 3.0}, "coll_ratio": {"val": 12.0, "target": 15.0},
        "coll_inc_loan": {"val": 1.5, "target": 2.0}, "coll_succ": {"val": 96.0, "target": 98.0},
        "coll_act_dev": {"val": 82.0, "target": 90.0}, "coll_cbk": {"val": 0.02, "target": 0.05},
        "coll_csat": {"val": 4.6, "target": 4.8}, "coll_ttft": {"val": 3.0, "target": 2.0},
        "coll_take": {"val": 2.1, "target": 2.5}, "vl_pen": {"val": 14.0, "target": 18.0},
        "vl_port": {"val": 4.2, "target": 5.0}, "vl_def": {"val": 5.1, "target": 4.0},
        "vl_take": {"val": 82.0, "target": 85.0}, "vl_adop": {"val": 18.0, "target": 25.0},
        "vl_sim": {"val": 48.0, "target": 60.0}, "vl_cvr": {"val": 11.0, "target": 15.0},
        "vl_ctr": {"val": 1.8, "target": 2.5}, "ap_pen": {"val": 22.0, "target": 30.0},
        "ap_orig": {"val": 2.1, "target": 3.0}, "ap_rep": {"val": 68.0, "target": 75.0},
        "ap_csat": {"val": 4.8, "target": 5.0}, "ap_cvr": {"val": 13.0, "target": 18.0},
        "ap_ctr": {"val": 1.2, "target": 2.0}, "rl_pen": {"val": 7.2, "target": 10.0},
        "rl_port": {"val": 0.4, "target": 0.6}, "rl_def": {"val": 3.1, "target": 2.5},
        "rl_total": {"val": 25.0, "target": 35.0}, "rl_moto": {"val": 145.0, "target": 200.0},
        "rl_csat": {"val": 4.7, "target": 5.0}, "rl_cvr": {"val": 9.2, "target": 12.0}
    },
    "Dic 2025": { "pen": {"val": 32.2, "target": 35.0}, "ret": {"val": 40.8, "target": 41.0}, "lend": {"val": 3.4, "target": 4.0}, "cash": {"val": 5.0, "target": 5.0}, "avg_bal": {"val": 1.68, "target": 1.9}, "card_succ": {"val": 85.5, "target": 95.0}, "util_succ": {"val": 94.2, "target": 100.0}, "ces": {"val": 8578.46, "target": 10000.0}, "nps": {"val": 24.85, "target": 50.0}, "ctr": {"val": 41.52, "target": 45.0}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 11.8, "target": 15.0}, "wallet_mau": {"val": 7.8, "target": 10.0}, "precard_tpv": {"val": 3.5, "target": 5.0}, "precard_tpn": {"val": 14.8, "target": 20.0}, "utility_tpv": {"val": 1.1, "target": 2.0}, "utility_tpn": {"val": 4.5, "target": 6.0}, "coll_vendors": {"val": 1.3, "target": 2.0}, "coll_tpn": {"val": 39.5, "target": 50.0}, "coll_tpv": {"val": 2.2, "target": 3.0}, "coll_ratio": {"val": 11.5, "target": 15.0}, "coll_inc_loan": {"val": 1.4, "target": 2.0}, "coll_succ": {"val": 94.8, "target": 98.0}, "coll_act_dev": {"val": 79.5, "target": 90.0}, "coll_cbk": {"val": 0.03, "target": 0.05}, "coll_csat": {"val": 4.5, "target": 4.8}, "coll_ttft": {"val": 3.2, "target": 2.0}, "coll_take": {"val": 2.0, "target": 2.5}, "vl_pen": {"val": 13.2, "target": 18.0}, "vl_port": {"val": 3.9, "target": 5.0}, "vl_def": {"val": 5.4, "target": 4.0}, "vl_take": {"val": 80.0, "target": 85.0}, "vl_adop": {"val": 17.0, "target": 25.0}, "vl_sim": {"val": 45.0, "target": 60.0}, "vl_cvr": {"val": 10.5, "target": 15.0}, "vl_ctr": {"val": 1.7, "target": 2.5}, "ap_pen": {"val": 20.5, "target": 30.0}, "ap_orig": {"val": 1.9, "target": 3.0}, "ap_rep": {"val": 65.0, "target": 75.0}, "ap_csat": {"val": 4.7, "target": 5.0}, "ap_cvr": {"val": 12.0, "target": 18.0}, "ap_ctr": {"val": 1.1, "target": 2.0}, "rl_pen": {"val": 6.8, "target": 10.0}, "rl_port": {"val": 0.35, "target": 0.6}, "rl_def": {"val": 3.3, "target": 2.5}, "rl_total": {"val": 23.0, "target": 35.0}, "rl_moto": {"val": 138.0, "target": 200.0}, "rl_csat": {"val": 4.6, "target": 5.0}, "rl_cvr": {"val": 8.8, "target": 12.0} },
    "Nov 2025": { "pen": {"val": 31.5, "target": 34.0}, "ret": {"val": 39.8, "target": 40.0}, "lend": {"val": 3.2, "target": 3.8}, "cash": {"val": 4.8, "target": 5.2}, "avg_bal": {"val": 1.58, "target": 1.85}, "card_succ": {"val": 83.2, "target": 94.0}, "util_succ": {"val": 93.5, "target": 99.0}, "ces": {"val": 8520.25, "target": 9800.0}, "nps": {"val": 23.95, "target": 48.5}, "ctr": {"val": 40.85, "target": 44.0}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 11.2, "target": 14.5}, "wallet_mau": {"val": 7.5, "target": 9.8}, "precard_tpv": {"val": 3.3, "target": 4.8}, "precard_tpn": {"val": 14.2, "target": 19.0}, "utility_tpv": {"val": 1.05, "target": 1.9}, "utility_tpn": {"val": 4.3, "target": 5.8}, "coll_vendors": {"val": 1.25, "target": 1.9}, "coll_tpn": {"val": 38.0, "target": 49.0}, "coll_tpv": {"val": 2.1, "target": 2.9}, "coll_ratio": {"val": 11.2, "target": 14.5}, "coll_inc_loan": {"val": 1.35, "target": 1.9}, "coll_succ": {"val": 94.0, "target": 97.5}, "coll_act_dev": {"val": 78.0, "target": 89.0}, "coll_cbk": {"val": 0.032, "target": 0.05}, "coll_csat": {"val": 4.48, "target": 4.75}, "coll_ttft": {"val": 3.3, "target": 2.1}, "coll_take": {"val": 1.95, "target": 2.4}, "vl_pen": {"val": 13.5, "target": 17.5}, "vl_port": {"val": 3.7, "target": 4.8}, "vl_def": {"val": 5.5, "target": 4.1}, "vl_take": {"val": 79.0, "target": 84.0}, "vl_adop": {"val": 16.5, "target": 24.0}, "vl_sim": {"val": 43.5, "target": 59.0}, "vl_cvr": {"val": 10.2, "target": 14.5}, "vl_ctr": {"val": 1.65, "target": 2.4}, "ap_pen": {"val": 20.0, "target": 29.0}, "ap_orig": {"val": 1.85, "target": 2.9}, "ap_rep": {"val": 64.0, "target": 74.0}, "ap_csat": {"val": 4.68, "target": 4.95}, "ap_cvr": {"val": 11.8, "target": 17.5}, "ap_ctr": {"val": 1.08, "target": 1.9}, "rl_pen": {"val": 6.5, "target": 9.8}, "rl_port": {"val": 0.33, "target": 0.58}, "rl_def": {"val": 3.4, "target": 2.6}, "rl_total": {"val": 22.2, "target": 34.0}, "rl_moto": {"val": 132.0, "target": 198.0}, "rl_csat": {"val": 4.58, "target": 4.95}, "rl_cvr": {"val": 8.6, "target": 11.8} },
    "Oct 2025": { "pen": {"val": 30.8, "target": 33.5}, "ret": {"val": 39.0, "target": 39.5}, "lend": {"val": 3.0, "target": 3.6}, "cash": {"val": 4.6, "target": 5.3}, "avg_bal": {"val": 1.65, "target": 1.8}, "card_succ": {"val": 81.8, "target": 93.5}, "util_succ": {"val": 96.2, "target": 99.5}, "ces": {"val": 8490.12, "target": 9650.0}, "nps": {"val": 24.20, "target": 49.0}, "ctr": {"val": 40.15, "target": 43.5}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 10.8, "target": 14.2}, "wallet_mau": {"val": 7.4, "target": 9.6}, "precard_tpv": {"val": 3.2, "target": 4.6}, "precard_tpn": {"val": 14.0, "target": 18.8}, "utility_tpv": {"val": 1.0, "target": 1.85}, "utility_tpn": {"val": 4.25, "target": 5.6}, "coll_vendors": {"val": 1.2, "target": 1.85}, "coll_tpn": {"val": 37.2, "target": 48.5}, "coll_tpv": {"val": 2.05, "target": 2.85}, "coll_ratio": {"val": 11.0, "target": 14.2}, "coll_inc_loan": {"val": 1.32, "target": 1.85}, "coll_succ": {"val": 93.8, "target": 97.2}, "coll_act_dev": {"val": 77.8, "target": 88.5}, "coll_cbk": {"val": 0.033, "target": 0.05}, "coll_csat": {"val": 4.46, "target": 4.72}, "coll_ttft": {"val": 3.35, "target": 2.15}, "coll_take": {"val": 1.92, "target": 2.38}, "vl_pen": {"val": 13.8, "target": 17.2}, "vl_port": {"val": 3.65, "target": 4.6}, "vl_def": {"val": 5.6, "target": 4.15}, "vl_take": {"val": 79.5, "target": 83.5}, "vl_adop": {"val": 16.2, "target": 23.5}, "vl_sim": {"val": 43.2, "target": 58.5}, "vl_cvr": {"val": 10.0, "target": 14.2}, "vl_ctr": {"val": 1.62, "target": 2.35}, "ap_pen": {"val": 19.8, "target": 28.5}, "ap_orig": {"val": 1.82, "target": 2.85}, "ap_rep": {"val": 63.2, "target": 73.5}, "ap_csat": {"val": 4.65, "target": 4.92}, "ap_cvr": {"val": 11.6, "target": 17.2}, "ap_ctr": {"val": 1.06, "target": 1.85}, "rl_pen": {"val": 6.4, "target": 9.6}, "rl_port": {"val": 0.32, "target": 0.57}, "rl_def": {"val": 3.45, "target": 2.65}, "rl_total": {"val": 21.8, "target": 33.5}, "rl_moto": {"val": 130.0, "target": 196.0}, "rl_csat": {"val": 4.56, "target": 4.92}, "rl_cvr": {"val": 8.5, "target": 11.6} },
    "Sep 2025": { "pen": {"val": 30.1, "target": 33.0}, "ret": {"val": 38.2, "target": 39.0}, "lend": {"val": 4.8, "target": 3.5}, "cash": {"val": 4.5, "target": 5.5}, "avg_bal": {"val": 1.62, "target": 1.75}, "card_succ": {"val": 80.5, "target": 93.0}, "util_succ": {"val": 95.8, "target": 98.0}, "ces": {"val": 8450.0, "target": 9500.0}, "nps": {"val": 23.5, "target": 48.0}, "ctr": {"val": 39.8, "target": 43.0}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 10.2, "target": 14.0}, "wallet_mau": {"val": 7.2, "target": 9.5}, "precard_tpv": {"val": 3.1, "target": 4.5}, "precard_tpn": {"val": 13.5, "target": 18.0}, "utility_tpv": {"val": 0.9, "target": 1.8}, "utility_tpn": {"val": 4.1, "target": 5.5}, "coll_vendors": {"val": 1.1, "target": 1.8}, "coll_tpn": {"val": 35.8, "target": 48.0}, "coll_tpv": {"val": 2.0, "target": 2.8}, "coll_ratio": {"val": 10.8, "target": 14.0}, "coll_inc_loan": {"val": 1.2, "target": 1.8}, "coll_succ": {"val": 93.5, "target": 97.0}, "coll_act_dev": {"val": 77.2, "target": 88.0}, "coll_cbk": {"val": 0.035, "target": 0.05}, "coll_csat": {"val": 4.4, "target": 4.7}, "coll_ttft": {"val": 3.4, "target": 2.2}, "coll_take": {"val": 1.9, "target": 2.3}, "vl_pen": {"val": 14.0, "target": 17.0}, "vl_port": {"val": 3.5, "target": 4.5}, "vl_def": {"val": 5.8, "target": 4.2}, "vl_take": {"val": 78.2, "target": 83.0}, "vl_adop": {"val": 15.8, "target": 23.0}, "vl_sim": {"val": 42.5, "target": 58.0}, "vl_cvr": {"val": 9.8, "target": 14.0}, "vl_ctr": {"val": 1.5, "target": 2.2}, "ap_pen": {"val": 19.2, "target": 28.0}, "ap_orig": {"val": 1.7, "target": 2.8}, "ap_rep": {"val": 63.5, "target": 73.0}, "ap_csat": {"val": 4.6, "target": 4.9}, "ap_cvr": {"val": 11.5, "target": 16.5}, "ap_ctr": {"val": 1.0, "target": 1.8}, "rl_pen": {"val": 6.2, "target": 9.5}, "rl_port": {"val": 0.30, "target": 0.55}, "rl_def": {"val": 3.6, "target": 2.7}, "rl_total": {"val": 21.5, "target": 33.0}, "rl_moto": {"val": 125.0, "target": 195.0}, "rl_csat": {"val": 4.5, "target": 4.9}, "rl_cvr": {"val": 8.2, "target": 11.5} },
}

# --- DATOS URUGUAY ---
stats_uruguay = {
    "Feb 2026": { "pen": {"val": 29.8, "target": 36.5}, "ret": {"val": 36.5, "target": 39.5}, "lend": {"val": 4.6, "target": 3.8}, "cash": {"val": 4.8, "target": 5.8}, "avg_bal": {"val": 1.65, "target": 2.7}, "card_succ": {"val": 79.8, "target": 92.0}, "util_succ": {"val": 96.5, "target": 100.0}, "ces": {"val": 8025.80, "target": 9800.0}, "nps": {"val": 25.20, "target": 47.0}, "ctr": {"val": 40.55, "target": 44.0}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 11.5, "target": 13.8}, "wallet_mau": {"val": 7.6, "target": 9.5}, "precard_tpv": {"val": 3.5, "target": 4.8}, "precard_tpn": {"val": 14.5, "target": 19.0}, "utility_tpv": {"val": 1.15, "target": 1.95}, "utility_tpn": {"val": 4.5, "target": 5.8}, "coll_vendors": {"val": 1.35, "target": 1.95}, "coll_tpn": {"val": 40.2, "target": 47.0}, "coll_tpv": {"val": 2.25, "target": 2.95}, "coll_ratio": {"val": 11.2, "target": 13.8}, "coll_inc_loan": {"val": 1.42, "target": 1.95}, "coll_succ": {"val": 95.5, "target": 97.5}, "coll_act_dev": {"val": 79.5, "target": 87.0}, "coll_cbk": {"val": 0.028, "target": 0.05}, "coll_csat": {"val": 4.52, "target": 4.82}, "coll_ttft": {"val": 3.2, "target": 2.3}, "coll_take": {"val": 2.05, "target": 2.48}, "vl_pen": {"val": 13.5, "target": 17.5}, "vl_port": {"val": 4.1, "target": 4.8}, "vl_def": {"val": 5.4, "target": 4.2}, "vl_take": {"val": 80.2, "target": 84.0}, "vl_adop": {"val": 16.8, "target": 24.0}, "vl_sim": {"val": 44.5, "target": 57.0}, "vl_cvr": {"val": 10.5, "target": 14.0}, "vl_ctr": {"val": 1.75, "target": 2.4}, "ap_pen": {"val": 20.5, "target": 29.0}, "ap_orig": {"val": 1.95, "target": 2.9}, "ap_rep": {"val": 65.0, "target": 72.0}, "ap_csat": {"val": 4.72, "target": 5.0}, "ap_cvr": {"val": 12.2, "target": 17.0}, "ap_ctr": {"val": 1.12, "target": 1.95}, "rl_pen": {"val": 7.0, "target": 9.5}, "rl_port": {"val": 0.38, "target": 0.58}, "rl_def": {"val": 3.3, "target": 2.6}, "rl_total": {"val": 23.5, "target": 34.0}, "rl_moto": {"val": 135.0, "target": 185.0}, "rl_csat": {"val": 4.62, "target": 5.0}, "rl_cvr": {"val": 9.0, "target": 11.8} },
    "Ene 2026": {
        "pen": {"val": 28.5, "target": 35.0}, "ret": {"val": 35.2, "target": 38.0},
        "lend": {"val": 4.2, "target": 3.5}, "cash": {"val": 4.5, "target": 5.5},
        "avg_bal": {"val": 1.52, "target": 2.5}, "card_succ": {"val": 78.3, "target": 90.0},
        "util_succ": {"val": 95.8, "target": 100.0}, "ces": {"val": 7892.15, "target": 9500.0},
        "nps": {"val": 23.45, "target": 45.0}, "ctr": {"val": 38.92, "target": 42.0},
        "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100},
        "wallet_tpv": {"val": 10.8, "target": 13.0}, "wallet_mau": {"val": 7.1, "target": 9.0},
        "precard_tpv": {"val": 3.2, "target": 4.5}, "precard_tpn": {"val": 13.8, "target": 18.0},
        "utility_tpv": {"val": 1.0, "target": 1.8}, "utility_tpn": {"val": 4.2, "target": 5.5},
        "coll_vendors": {"val": 1.2, "target": 1.8}, "coll_tpn": {"val": 38.5, "target": 45.0},
        "coll_tpv": {"val": 2.1, "target": 2.8}, "coll_ratio": {"val": 10.5, "target": 13.0},
        "coll_inc_loan": {"val": 1.3, "target": 1.8}, "coll_succ": {"val": 94.2, "target": 96.0},
        "coll_act_dev": {"val": 76.8, "target": 85.0}, "coll_cbk": {"val": 0.03, "target": 0.05},
        "coll_csat": {"val": 4.4, "target": 4.7}, "coll_ttft": {"val": 3.5, "target": 2.5},
        "coll_take": {"val": 1.9, "target": 2.3}, "vl_pen": {"val": 12.5, "target": 16.0},
        "vl_port": {"val": 3.8, "target": 4.5}, "vl_def": {"val": 5.8, "target": 4.5},
        "vl_take": {"val": 78.5, "target": 82.0}, "vl_adop": {"val": 15.5, "target": 22.0},
        "vl_sim": {"val": 42.0, "target": 55.0}, "vl_cvr": {"val": 9.8, "target": 13.0},
        "vl_ctr": {"val": 1.6, "target": 2.2}, "ap_pen": {"val": 19.2, "target": 27.0},
        "ap_orig": {"val": 1.8, "target": 2.7}, "ap_rep": {"val": 62.5, "target": 70.0},
        "ap_csat": {"val": 4.6, "target": 4.9}, "ap_cvr": {"val": 11.5, "target": 16.0},
        "ap_ctr": {"val": 1.0, "target": 1.8}, "rl_pen": {"val": 6.5, "target": 9.0},
        "rl_port": {"val": 0.35, "target": 0.55}, "rl_def": {"val": 3.5, "target": 2.8},
        "rl_total": {"val": 22.0, "target": 32.0}, "rl_moto": {"val": 128.0, "target": 180.0},
        "rl_csat": {"val": 4.5, "target": 4.9}, "rl_cvr": {"val": 8.5, "target": 11.0}
    },
    "Dic 2025": { "pen": {"val": 27.8, "target": 33.0}, "ret": {"val": 36.5, "target": 37.0}, "lend": {"val": 3.8, "target": 3.8}, "cash": {"val": 4.3, "target": 5.0}, "avg_bal": {"val": 1.45, "target": 2.2}, "card_succ": {"val": 76.2, "target": 88.0}, "util_succ": {"val": 93.5, "target": 98.0}, "ces": {"val": 7654.32, "target": 9000.0}, "nps": {"val": 21.78, "target": 43.0}, "ctr": {"val": 37.15, "target": 40.0}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 10.2, "target": 12.5}, "wallet_mau": {"val": 6.8, "target": 8.5}, "precard_tpv": {"val": 3.0, "target": 4.2}, "precard_tpn": {"val": 13.1, "target": 17.0}, "utility_tpv": {"val": 0.9, "target": 1.7}, "utility_tpn": {"val": 4.0, "target": 5.2}, "coll_vendors": {"val": 1.1, "target": 1.7}, "coll_tpn": {"val": 36.8, "target": 43.0}, "coll_tpv": {"val": 1.95, "target": 2.6}, "coll_ratio": {"val": 10.0, "target": 12.5}, "coll_inc_loan": {"val": 1.2, "target": 1.7}, "coll_succ": {"val": 92.5, "target": 95.0}, "coll_act_dev": {"val": 74.2, "target": 83.0}, "coll_cbk": {"val": 0.04, "target": 0.05}, "coll_csat": {"val": 4.3, "target": 4.6}, "coll_ttft": {"val": 3.8, "target": 2.8}, "coll_take": {"val": 1.8, "target": 2.2}, "vl_pen": {"val": 11.8, "target": 15.0}, "vl_port": {"val": 3.5, "target": 4.2}, "vl_def": {"val": 6.1, "target": 4.8}, "vl_take": {"val": 76.2, "target": 80.0}, "vl_adop": {"val": 14.8, "target": 21.0}, "vl_sim": {"val": 39.5, "target": 52.0}, "vl_cvr": {"val": 9.2, "target": 12.5}, "vl_ctr": {"val": 1.5, "target": 2.0}, "ap_pen": {"val": 18.2, "target": 25.5}, "ap_orig": {"val": 1.7, "target": 2.5}, "ap_rep": {"val": 60.0, "target": 68.0}, "ap_csat": {"val": 4.5, "target": 4.8}, "ap_cvr": {"val": 10.8, "target": 15.0}, "ap_ctr": {"val": 0.95, "target": 1.7}, "rl_pen": {"val": 6.1, "target": 8.5}, "rl_port": {"val": 0.32, "target": 0.52}, "rl_def": {"val": 3.8, "target": 3.0}, "rl_total": {"val": 20.5, "target": 30.0}, "rl_moto": {"val": 121.0, "target": 175.0}, "rl_csat": {"val": 4.4, "target": 4.8}, "rl_cvr": {"val": 8.0, "target": 10.5} },
    "Nov 2025": { "pen": {"val": 27.2, "target": 32.5}, "ret": {"val": 35.8, "target": 37.5}, "lend": {"val": 3.6, "target": 3.7}, "cash": {"val": 4.2, "target": 5.2}, "avg_bal": {"val": 1.42, "target": 2.15}, "card_succ": {"val": 75.5, "target": 87.5}, "util_succ": {"val": 92.8, "target": 97.5}, "ces": {"val": 7580.25, "target": 8850.0}, "nps": {"val": 21.15, "target": 42.5}, "ctr": {"val": 36.50, "target": 39.5}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 9.8, "target": 12.2}, "wallet_mau": {"val": 6.6, "target": 8.3}, "precard_tpv": {"val": 2.9, "target": 4.1}, "precard_tpn": {"val": 12.8, "target": 16.8}, "utility_tpv": {"val": 0.88, "target": 1.68}, "utility_tpn": {"val": 3.9, "target": 5.1}, "coll_vendors": {"val": 1.08, "target": 1.68}, "coll_tpn": {"val": 36.0, "target": 42.5}, "coll_tpv": {"val": 1.88, "target": 2.55}, "coll_ratio": {"val": 9.8, "target": 12.2}, "coll_inc_loan": {"val": 1.18, "target": 1.68}, "coll_succ": {"val": 92.0, "target": 94.5}, "coll_act_dev": {"val": 73.5, "target": 82.5}, "coll_cbk": {"val": 0.041, "target": 0.05}, "coll_csat": {"val": 4.28, "target": 4.58}, "coll_ttft": {"val": 3.85, "target": 2.85}, "coll_take": {"val": 1.78, "target": 2.18}, "vl_pen": {"val": 11.5, "target": 14.8}, "vl_port": {"val": 3.42, "target": 4.15}, "vl_def": {"val": 6.2, "target": 4.9}, "vl_take": {"val": 75.5, "target": 79.5}, "vl_adop": {"val": 14.5, "target": 20.8}, "vl_sim": {"val": 38.8, "target": 51.5}, "vl_cvr": {"val": 9.0, "target": 12.2}, "vl_ctr": {"val": 1.48, "target": 1.98}, "ap_pen": {"val": 17.8, "target": 25.2}, "ap_orig": {"val": 1.65, "target": 2.48}, "ap_rep": {"val": 59.2, "target": 67.5}, "ap_csat": {"val": 4.48, "target": 4.78}, "ap_cvr": {"val": 10.5, "target": 14.8}, "ap_ctr": {"val": 0.92, "target": 1.68}, "rl_pen": {"val": 5.95, "target": 8.4}, "rl_port": {"val": 0.31, "target": 0.51}, "rl_def": {"val": 3.9, "target": 3.05}, "rl_total": {"val": 20.0, "target": 29.5}, "rl_moto": {"val": 118.0, "target": 173.0}, "rl_csat": {"val": 4.38, "target": 4.78}, "rl_cvr": {"val": 7.8, "target": 10.4} },
    "Oct 2025": { "pen": {"val": 26.5, "target": 32.0}, "ret": {"val": 35.0, "target": 37.0}, "lend": {"val": 3.5, "target": 3.65}, "cash": {"val": 4.1, "target": 5.1}, "avg_bal": {"val": 1.38, "target": 2.1}, "card_succ": {"val": 74.8, "target": 87.0}, "util_succ": {"val": 92.2, "target": 97.0}, "ces": {"val": 7510.50, "target": 8700.0}, "nps": {"val": 20.50, "target": 42.0}, "ctr": {"val": 35.85, "target": 39.0}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 9.5, "target": 12.0}, "wallet_mau": {"val": 6.5, "target": 8.2}, "precard_tpv": {"val": 2.85, "target": 4.0}, "precard_tpn": {"val": 12.6, "target": 16.5}, "utility_tpv": {"val": 0.86, "target": 1.65}, "utility_tpn": {"val": 3.85, "target": 5.05}, "coll_vendors": {"val": 1.05, "target": 1.65}, "coll_tpn": {"val": 35.5, "target": 42.0}, "coll_tpv": {"val": 1.85, "target": 2.52}, "coll_ratio": {"val": 9.65, "target": 12.0}, "coll_inc_loan": {"val": 1.15, "target": 1.65}, "coll_succ": {"val": 91.8, "target": 94.2}, "coll_act_dev": {"val": 73.0, "target": 82.0}, "coll_cbk": {"val": 0.042, "target": 0.05}, "coll_csat": {"val": 4.26, "target": 4.56}, "coll_ttft": {"val": 3.88, "target": 2.88}, "coll_take": {"val": 1.76, "target": 2.16}, "vl_pen": {"val": 11.2, "target": 14.6}, "vl_port": {"val": 3.38, "target": 4.1}, "vl_def": {"val": 6.3, "target": 4.95}, "vl_take": {"val": 75.0, "target": 79.0}, "vl_adop": {"val": 14.2, "target": 20.5}, "vl_sim": {"val": 38.2, "target": 51.0}, "vl_cvr": {"val": 8.85, "target": 12.0}, "vl_ctr": {"val": 1.46, "target": 1.96}, "ap_pen": {"val": 17.5, "target": 24.9}, "ap_orig": {"val": 1.62, "target": 2.45}, "ap_rep": {"val": 58.8, "target": 67.0}, "ap_csat": {"val": 4.46, "target": 4.76}, "ap_cvr": {"val": 10.3, "target": 14.6}, "ap_ctr": {"val": 0.90, "target": 1.66}, "rl_pen": {"val": 5.88, "target": 8.3}, "rl_port": {"val": 0.305, "target": 0.505}, "rl_def": {"val": 3.95, "target": 3.1}, "rl_total": {"val": 19.6, "target": 29.0}, "rl_moto": {"val": 116.0, "target": 172.0}, "rl_csat": {"val": 4.36, "target": 4.76}, "rl_cvr": {"val": 7.65, "target": 10.3} },
    "Sep 2025": { "pen": {"val": 26.0, "target": 31.5}, "ret": {"val": 34.2, "target": 36.5}, "lend": {"val": 3.3, "target": 3.6}, "cash": {"val": 4.0, "target": 5.0}, "avg_bal": {"val": 1.35, "target": 2.05}, "card_succ": {"val": 74.0, "target": 86.5}, "util_succ": {"val": 91.5, "target": 96.5}, "ces": {"val": 7440.0, "target": 8550.0}, "nps": {"val": 19.85, "target": 41.5}, "ctr": {"val": 35.20, "target": 38.5}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 9.2, "target": 11.8}, "wallet_mau": {"val": 6.3, "target": 8.0}, "precard_tpv": {"val": 2.75, "target": 3.9}, "precard_tpn": {"val": 12.3, "target": 16.2}, "utility_tpv": {"val": 0.82, "target": 1.62}, "utility_tpn": {"val": 3.75, "target": 4.95}, "coll_vendors": {"val": 1.0, "target": 1.62}, "coll_tpn": {"val": 34.8, "target": 41.5}, "coll_tpv": {"val": 1.8, "target": 2.48}, "coll_ratio": {"val": 9.5, "target": 11.8}, "coll_inc_loan": {"val": 1.1, "target": 1.62}, "coll_succ": {"val": 91.2, "target": 93.8}, "coll_act_dev": {"val": 72.2, "target": 81.5}, "coll_cbk": {"val": 0.043, "target": 0.05}, "coll_csat": {"val": 4.22, "target": 4.52}, "coll_ttft": {"val": 3.92, "target": 2.92}, "coll_take": {"val": 1.72, "target": 2.12}, "vl_pen": {"val": 10.8, "target": 14.2}, "vl_port": {"val": 3.3, "target": 4.05}, "vl_def": {"val": 6.5, "target": 5.0}, "vl_take": {"val": 74.2, "target": 78.5}, "vl_adop": {"val": 13.8, "target": 20.0}, "vl_sim": {"val": 37.5, "target": 50.5}, "vl_cvr": {"val": 8.65, "target": 11.8}, "vl_ctr": {"val": 1.42, "target": 1.92}, "ap_pen": {"val": 17.0, "target": 24.5}, "ap_orig": {"val": 1.58, "target": 2.42}, "ap_rep": {"val": 58.0, "target": 66.5}, "ap_csat": {"val": 4.42, "target": 4.72}, "ap_cvr": {"val": 10.0, "target": 14.2}, "ap_ctr": {"val": 0.88, "target": 1.62}, "rl_pen": {"val": 5.75, "target": 8.2}, "rl_port": {"val": 0.295, "target": 0.495}, "rl_def": {"val": 4.05, "target": 3.15}, "rl_total": {"val": 19.0, "target": 28.5}, "rl_moto": {"val": 113.0, "target": 170.0}, "rl_csat": {"val": 4.32, "target": 4.72}, "rl_cvr": {"val": 7.45, "target": 10.0} },
}

# --- DATOS CHILE ---
stats_chile = {
    "Feb 2026": {
        "pen": {"val": 27.2, "target": 33.5}, "ret": {"val": 34.0, "target": 37.5},
        "lend": {"val": 4.2, "target": 3.5}, "cash": {"val": 4.5, "target": 5.3},
        "avg_bal": {"val": 1.55, "target": 2.5}, "card_succ": {"val": 77.0, "target": 90.0},
        "util_succ": {"val": 95.5, "target": 99.0}, "ces": {"val": 7620.45, "target": 9300.0},
        "nps": {"val": 22.85, "target": 44.0}, "ctr": {"val": 37.95, "target": 41.5},
        "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100},
        "wallet_tpv": {"val": 10.5, "target": 12.8}, "wallet_mau": {"val": 7.0, "target": 9.0},
        "precard_tpv": {"val": 3.2, "target": 4.3}, "precard_tpn": {"val": 13.2, "target": 17.0},
        "utility_tpv": {"val": 1.0, "target": 1.75}, "utility_tpn": {"val": 4.1, "target": 5.3},
        "coll_vendors": {"val": 1.15, "target": 1.75}, "coll_tpn": {"val": 37.5, "target": 44.0},
        "coll_tpv": {"val": 2.05, "target": 2.7}, "coll_ratio": {"val": 10.5, "target": 12.8},
        "coll_inc_loan": {"val": 1.32, "target": 1.75}, "coll_succ": {"val": 94.2, "target": 96.5},
        "coll_act_dev": {"val": 75.0, "target": 84.0}, "coll_cbk": {"val": 0.037, "target": 0.05},
        "coll_csat": {"val": 4.42, "target": 4.72}, "coll_ttft": {"val": 3.5, "target": 2.6},
        "coll_take": {"val": 1.85, "target": 2.28}, "vl_pen": {"val": 12.0, "target": 16.0},
        "vl_port": {"val": 3.8, "target": 4.5}, "vl_def": {"val": 5.8, "target": 4.5},
        "vl_take": {"val": 77.0, "target": 82.0}, "vl_adop": {"val": 15.2, "target": 22.0},
        "vl_sim": {"val": 41.0, "target": 52.0}, "vl_cvr": {"val": 9.5, "target": 13.0},
        "vl_ctr": {"val": 1.52, "target": 2.2}, "ap_pen": {"val": 18.8, "target": 27.0},
        "ap_orig": {"val": 1.75, "target": 2.7}, "ap_rep": {"val": 61.0, "target": 69.0},
        "ap_csat": {"val": 4.62, "target": 4.95}, "ap_cvr": {"val": 11.0, "target": 15.5},
        "ap_ctr": {"val": 1.02, "target": 1.85}, "rl_pen": {"val": 6.5, "target": 9.2},
        "rl_port": {"val": 0.35, "target": 0.53}, "rl_def": {"val": 3.75, "target": 3.0},
        "rl_total": {"val": 21.0, "target": 30.5}, "rl_moto": {"val": 123.0, "target": 175.0},
        "rl_csat": {"val": 4.52, "target": 4.95}, "rl_cvr": {"val": 8.3, "target": 11.0}
    },
    "Ene 2026": {
        "pen": {"val": 25.8, "target": 32.0}, "ret": {"val": 32.5, "target": 36.0},
        "lend": {"val": 3.8, "target": 3.2}, "cash": {"val": 4.2, "target": 5.0},
        "avg_bal": {"val": 1.42, "target": 2.3}, "card_succ": {"val": 75.5, "target": 88.0},
        "util_succ": {"val": 94.2, "target": 98.0}, "ces": {"val": 7456.89, "target": 9000.0},
        "nps": {"val": 21.15, "target": 42.0}, "ctr": {"val": 36.28, "target": 40.0},
        "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100},
        "wallet_tpv": {"val": 9.8, "target": 12.0}, "wallet_mau": {"val": 6.5, "target": 8.5},
        "precard_tpv": {"val": 2.9, "target": 4.0}, "precard_tpn": {"val": 12.5, "target": 16.0},
        "utility_tpv": {"val": 0.9, "target": 1.6}, "utility_tpn": {"val": 3.8, "target": 5.0},
        "coll_vendors": {"val": 1.0, "target": 1.6}, "coll_tpn": {"val": 35.2, "target": 42.0},
        "coll_tpv": {"val": 1.9, "target": 2.5}, "coll_ratio": {"val": 9.8, "target": 12.0},
        "coll_inc_loan": {"val": 1.2, "target": 1.6}, "coll_succ": {"val": 92.8, "target": 95.0},
        "coll_act_dev": {"val": 72.5, "target": 82.0}, "coll_cbk": {"val": 0.04, "target": 0.05},
        "coll_csat": {"val": 4.3, "target": 4.6}, "coll_ttft": {"val": 3.8, "target": 2.8},
        "coll_take": {"val": 1.7, "target": 2.1}, "vl_pen": {"val": 11.2, "target": 15.0},
        "vl_port": {"val": 3.5, "target": 4.2}, "vl_def": {"val": 6.2, "target": 4.8},
        "vl_take": {"val": 75.0, "target": 80.0}, "vl_adop": {"val": 14.0, "target": 20.0},
        "vl_sim": {"val": 38.5, "target": 50.0}, "vl_cvr": {"val": 8.9, "target": 12.0},
        "vl_ctr": {"val": 1.4, "target": 2.0}, "ap_pen": {"val": 17.5, "target": 25.0},
        "ap_orig": {"val": 1.6, "target": 2.5}, "ap_rep": {"val": 58.0, "target": 66.0},
        "ap_csat": {"val": 4.5, "target": 4.8}, "ap_cvr": {"val": 10.2, "target": 14.5},
        "ap_ctr": {"val": 0.9, "target": 1.7}, "rl_pen": {"val": 5.8, "target": 8.5},
        "rl_port": {"val": 0.3, "target": 0.5}, "rl_def": {"val": 4.0, "target": 3.2},
        "rl_total": {"val": 19.5, "target": 28.0}, "rl_moto": {"val": 115.0, "target": 165.0},
        "rl_csat": {"val": 4.4, "target": 4.8}, "rl_cvr": {"val": 7.8, "target": 10.0}
    },
    "Dic 2025": { "pen": {"val": 24.5, "target": 30.0}, "ret": {"val": 33.8, "target": 35.0}, "lend": {"val": 3.5, "target": 3.5}, "cash": {"val": 4.0, "target": 4.8}, "avg_bal": {"val": 1.35, "target": 2.1}, "card_succ": {"val": 73.2, "target": 86.0}, "util_succ": {"val": 92.0, "target": 96.0}, "ces": {"val": 7234.56, "target": 8700.0}, "nps": {"val": 19.85, "target": 40.0}, "ctr": {"val": 34.92, "target": 38.0}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 9.2, "target": 11.5}, "wallet_mau": {"val": 6.2, "target": 8.0}, "precard_tpv": {"val": 2.7, "target": 3.8}, "precard_tpn": {"val": 11.8, "target": 15.0}, "utility_tpv": {"val": 0.85, "target": 1.5}, "utility_tpn": {"val": 3.6, "target": 4.8}, "coll_vendors": {"val": 0.95, "target": 1.5}, "coll_tpn": {"val": 33.5, "target": 40.0}, "coll_tpv": {"val": 1.75, "target": 2.3}, "coll_ratio": {"val": 9.2, "target": 11.5}, "coll_inc_loan": {"val": 1.1, "target": 1.5}, "coll_succ": {"val": 90.5, "target": 93.0}, "coll_act_dev": {"val": 70.0, "target": 80.0}, "coll_cbk": {"val": 0.05, "target": 0.05}, "coll_csat": {"val": 4.2, "target": 4.5}, "coll_ttft": {"val": 4.1, "target": 3.0}, "coll_take": {"val": 1.6, "target": 2.0}, "vl_pen": {"val": 10.5, "target": 14.0}, "vl_port": {"val": 3.2, "target": 4.0}, "vl_def": {"val": 6.5, "target": 5.0}, "vl_take": {"val": 72.8, "target": 78.0}, "vl_adop": {"val": 13.2, "target": 19.0}, "vl_sim": {"val": 36.0, "target": 48.0}, "vl_cvr": {"val": 8.4, "target": 11.5}, "vl_ctr": {"val": 1.3, "target": 1.9}, "ap_pen": {"val": 16.5, "target": 23.5}, "ap_orig": {"val": 1.5, "target": 2.3}, "ap_rep": {"val": 55.5, "target": 64.0}, "ap_csat": {"val": 4.4, "target": 4.7}, "ap_cvr": {"val": 9.6, "target": 14.0}, "ap_ctr": {"val": 0.85, "target": 1.5}, "rl_pen": {"val": 5.5, "target": 8.0}, "rl_port": {"val": 0.28, "target": 0.48}, "rl_def": {"val": 4.2, "target": 3.5}, "rl_total": {"val": 18.2, "target": 26.5}, "rl_moto": {"val": 108.0, "target": 160.0}, "rl_csat": {"val": 4.3, "target": 4.7}, "rl_cvr": {"val": 7.3, "target": 9.5} },
    "Nov 2025": { "pen": {"val": 24.0, "target": 29.5}, "ret": {"val": 33.2, "target": 34.8}, "lend": {"val": 3.3, "target": 3.45}, "cash": {"val": 3.9, "target": 4.75}, "avg_bal": {"val": 1.32, "target": 2.05}, "card_succ": {"val": 72.5, "target": 85.5}, "util_succ": {"val": 91.5, "target": 95.5}, "ces": {"val": 7180.30, "target": 8600.0}, "nps": {"val": 19.25, "target": 39.5}, "ctr": {"val": 34.35, "target": 37.5}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 8.9, "target": 11.3}, "wallet_mau": {"val": 6.0, "target": 7.9}, "precard_tpv": {"val": 2.65, "target": 3.75}, "precard_tpn": {"val": 11.5, "target": 14.8}, "utility_tpv": {"val": 0.83, "target": 1.48}, "utility_tpn": {"val": 3.55, "target": 4.75}, "coll_vendors": {"val": 0.92, "target": 1.48}, "coll_tpn": {"val": 33.0, "target": 39.5}, "coll_tpv": {"val": 1.72, "target": 2.28}, "coll_ratio": {"val": 9.0, "target": 11.3}, "coll_inc_loan": {"val": 1.08, "target": 1.48}, "coll_succ": {"val": 90.2, "target": 92.5}, "coll_act_dev": {"val": 69.5, "target": 79.5}, "coll_cbk": {"val": 0.051, "target": 0.05}, "coll_csat": {"val": 4.18, "target": 4.48}, "coll_ttft": {"val": 4.15, "target": 3.05}, "coll_take": {"val": 1.58, "target": 1.98}, "vl_pen": {"val": 10.2, "target": 13.8}, "vl_port": {"val": 3.15, "target": 3.95}, "vl_def": {"val": 6.6, "target": 5.05}, "vl_take": {"val": 72.2, "target": 77.5}, "vl_adop": {"val": 12.9, "target": 18.8}, "vl_sim": {"val": 35.5, "target": 47.5}, "vl_cvr": {"val": 8.3, "target": 11.3}, "vl_ctr": {"val": 1.28, "target": 1.88}, "ap_pen": {"val": 16.2, "target": 23.2}, "ap_orig": {"val": 1.48, "target": 2.28}, "ap_rep": {"val": 55.0, "target": 63.5}, "ap_csat": {"val": 4.38, "target": 4.68}, "ap_cvr": {"val": 9.4, "target": 13.8}, "ap_ctr": {"val": 0.83, "target": 1.48}, "rl_pen": {"val": 5.4, "target": 7.9}, "rl_port": {"val": 0.27, "target": 0.47}, "rl_def": {"val": 4.3, "target": 3.55}, "rl_total": {"val": 17.8, "target": 26.2}, "rl_moto": {"val": 106.0, "target": 158.0}, "rl_csat": {"val": 4.28, "target": 4.68}, "rl_cvr": {"val": 7.2, "target": 9.4} },
    "Oct 2025": { "pen": {"val": 23.5, "target": 29.0}, "ret": {"val": 32.6, "target": 34.5}, "lend": {"val": 3.2, "target": 3.4}, "cash": {"val": 3.85, "target": 4.7}, "avg_bal": {"val": 1.29, "target": 2.0}, "card_succ": {"val": 72.0, "target": 85.0}, "util_succ": {"val": 91.0, "target": 95.0}, "ces": {"val": 7125.80, "target": 8500.0}, "nps": {"val": 18.65, "target": 39.0}, "ctr": {"val": 33.80, "target": 37.0}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 8.6, "target": 11.0}, "wallet_mau": {"val": 5.9, "target": 7.8}, "precard_tpv": {"val": 2.6, "target": 3.7}, "precard_tpn": {"val": 11.3, "target": 14.5}, "utility_tpv": {"val": 0.81, "target": 1.45}, "utility_tpn": {"val": 3.5, "target": 4.7}, "coll_vendors": {"val": 0.9, "target": 1.45}, "coll_tpn": {"val": 32.5, "target": 39.0}, "coll_tpv": {"val": 1.7, "target": 2.25}, "coll_ratio": {"val": 8.8, "target": 11.0}, "coll_inc_loan": {"val": 1.06, "target": 1.45}, "coll_succ": {"val": 89.8, "target": 92.0}, "coll_act_dev": {"val": 69.0, "target": 79.0}, "coll_cbk": {"val": 0.052, "target": 0.05}, "coll_csat": {"val": 4.16, "target": 4.46}, "coll_ttft": {"val": 4.2, "target": 3.1}, "coll_take": {"val": 1.56, "target": 1.96}, "vl_pen": {"val": 9.9, "target": 13.5}, "vl_port": {"val": 3.1, "target": 3.9}, "vl_def": {"val": 6.7, "target": 5.1}, "vl_take": {"val": 71.5, "target": 77.0}, "vl_adop": {"val": 12.6, "target": 18.5}, "vl_sim": {"val": 35.0, "target": 47.0}, "vl_cvr": {"val": 8.2, "target": 11.0}, "vl_ctr": {"val": 1.26, "target": 1.85}, "ap_pen": {"val": 15.9, "target": 22.9}, "ap_orig": {"val": 1.46, "target": 2.25}, "ap_rep": {"val": 54.5, "target": 63.0}, "ap_csat": {"val": 4.36, "target": 4.66}, "ap_cvr": {"val": 9.2, "target": 13.5}, "ap_ctr": {"val": 0.81, "target": 1.45}, "rl_pen": {"val": 5.3, "target": 7.8}, "rl_port": {"val": 0.265, "target": 0.465}, "rl_def": {"val": 4.4, "target": 3.6}, "rl_total": {"val": 17.5, "target": 25.9}, "rl_moto": {"val": 104.0, "target": 156.0}, "rl_csat": {"val": 4.26, "target": 4.66}, "rl_cvr": {"val": 7.1, "target": 9.2} },
    "Sep 2025": { "pen": {"val": 23.0, "target": 28.5}, "ret": {"val": 32.0, "target": 34.0}, "lend": {"val": 3.0, "target": 3.35}, "cash": {"val": 3.75, "target": 4.65}, "avg_bal": {"val": 1.25, "target": 1.95}, "card_succ": {"val": 71.5, "target": 84.5}, "util_succ": {"val": 90.5, "target": 94.5}, "ces": {"val": 7070.0, "target": 8400.0}, "nps": {"val": 18.05, "target": 38.5}, "ctr": {"val": 33.25, "target": 36.5}, "pend_psp": {"val": 0, "target": 100}, "pend_ap": {"val": 0, "target": 100}, "wallet_tpv": {"val": 8.3, "target": 10.8}, "wallet_mau": {"val": 5.8, "target": 7.6}, "precard_tpv": {"val": 2.55, "target": 3.65}, "precard_tpn": {"val": 11.0, "target": 14.2}, "utility_tpv": {"val": 0.78, "target": 1.42}, "utility_tpn": {"val": 3.45, "target": 4.65}, "coll_vendors": {"val": 0.88, "target": 1.42}, "coll_tpn": {"val": 32.0, "target": 38.5}, "coll_tpv": {"val": 1.68, "target": 2.22}, "coll_ratio": {"val": 8.6, "target": 10.8}, "coll_inc_loan": {"val": 1.04, "target": 1.42}, "coll_succ": {"val": 89.5, "target": 91.5}, "coll_act_dev": {"val": 68.5, "target": 78.5}, "coll_cbk": {"val": 0.053, "target": 0.05}, "coll_csat": {"val": 4.14, "target": 4.44}, "coll_ttft": {"val": 4.25, "target": 3.15}, "coll_take": {"val": 1.54, "target": 1.94}, "vl_pen": {"val": 9.6, "target": 13.2}, "vl_port": {"val": 3.05, "target": 3.85}, "vl_def": {"val": 6.8, "target": 5.15}, "vl_take": {"val": 71.0, "target": 76.5}, "vl_adop": {"val": 12.3, "target": 18.2}, "vl_sim": {"val": 34.5, "target": 46.5}, "vl_cvr": {"val": 8.0, "target": 10.8}, "vl_ctr": {"val": 1.24, "target": 1.82}, "ap_pen": {"val": 15.6, "target": 22.6}, "ap_orig": {"val": 1.44, "target": 2.22}, "ap_rep": {"val": 54.0, "target": 62.5}, "ap_csat": {"val": 4.34, "target": 4.64}, "ap_cvr": {"val": 9.0, "target": 13.2}, "ap_ctr": {"val": 0.79, "target": 1.42}, "rl_pen": {"val": 5.2, "target": 7.7}, "rl_port": {"val": 0.26, "target": 0.46}, "rl_def": {"val": 4.5, "target": 3.65}, "rl_total": {"val": 17.2, "target": 25.6}, "rl_moto": {"val": 102.0, "target": 154.0}, "rl_csat": {"val": 4.24, "target": 4.64}, "rl_cvr": {"val": 7.0, "target": 9.0} },
}

# Diccionario para seleccionar país
stats_by_country = {
    'Argentina': stats_argentina,
    'Uruguay': stats_uruguay,
    'Chile': stats_chile
}

# --- MAPEOS DE ESTRUCTURA PARA VISTA TABULAR ---
ESTRUCTURA = {
    "LENDING": {
        "VENDOR LENDING": ["vl_pen", "vl_port", "vl_def", "vl_take", "vl_adop", "vl_sim", "vl_cvr", "vl_ctr"],
        "ADVANCE PAYOUTS": ["ap_pen", "ap_orig", "ap_rep", "ap_csat", "ap_cvr", "ap_ctr"],
        "RIDER LENDING": ["rl_pen", "rl_port", "rl_def", "rl_total", "rl_moto", "rl_csat", "rl_cvr"]
    },
    "WALLET": {
        "VENDOR WALLET": ["pen", "ret", "avg_bal", "wallet_tpv", "wallet_mau", "pend_psp", "card_succ", "precard_tpv", "precard_tpn", "utility_tpv", "utility_tpn", "util_succ", "nps", "ces", "ctr"],
        "COLLECTION SOLUTIONS": ["coll_vendors", "coll_tpn", "coll_tpv", "coll_ratio", "coll_succ", "coll_inc_loan", "coll_act_dev", "coll_cbk", "coll_csat", "coll_ttft", "coll_take"]
    }
}

NOMBRES = {
    "vl_pen": "Penetration (%)", "vl_port": "Portfolio (€M)", "vl_def": "Default Rate (%)", "vl_take": "Take Rate (%)", "vl_adop": "Adoption (%)", "vl_sim": "Simulator Access (%)", "vl_cvr": "CVR (%)", "vl_ctr": "CTR (%)",
    "ap_pen": "Penetration (%)", "ap_orig": "Origination (€M)", "ap_rep": "Repeat Rate (%)", "ap_csat": "CSAT", "ap_cvr": "CVR (%)", "ap_ctr": "CTR (%)",
    "rl_pen": "Penetration (%)", "rl_port": "Portfolio (€M)", "rl_def": "Default Rate (%)", "rl_total": "Total Reach (%)", "rl_moto": "Motorcycle Loans", "rl_csat": "CSAT", "rl_cvr": "CVR (%)",
    "pen": "Penetration (%)", "ret": "Retention (%)", "avg_bal": "Avg Balance (€M)", "wallet_tpv": "Wallet TPV (€M)", "wallet_mau": "Wallet MAU (K)", "pend_psp": "PSP Migration", "card_succ": "Card Success (%)", "precard_tpv": "Card TPV (€M)", "precard_tpn": "Card TPN (K)", "utility_tpv": "Utility TPV (€M)", "utility_tpn": "Utility TPN (K)", "util_succ": "Utility Success (%)", "nps": "NPS", "ces": "CES Score", "ctr": "CTR (%)",
    "coll_vendors": "Active Vendors (K)", "coll_tpn": "TPN (K)", "coll_tpv": "TPV (€M)", "coll_ratio": "Platform Ratio (%)", "coll_succ": "Success Rate (%)", "coll_inc_loan": "Incl. Loan (x)", "coll_act_dev": "Active Devices (%)", "coll_cbk": "Callback Rate (%)", "coll_csat": "CSAT", "coll_ttft": "TTFT (days)", "coll_take": "Take Rate (%)"
}

# --- FUNCIÓN GENERAR TABLA PARA VISTA TABULAR (MEJORADA MULTI-PAÍS) ---
def generar_df(paises_sel, meses_disponibles):
    filas = []
    
    for pais in paises_sel:
        data_pais = stats_by_country.get(pais, {})
        
        # Ordenar meses de más antiguo a más nuevo
        meses_ordenados = sorted(meses_disponibles, key=lambda x: (
            int(x.split()[1]),  # Año
            {"Sep": 9, "Oct": 10, "Nov": 11, "Dic": 12, "Ene": 1, "Feb": 2}[x.split()[0]]  # Mes
        ))
        
        for grupo, subcats in ESTRUCTURA.items():
            for subcat, llaves in subcats.items():
                for k in llaves:
                    fila = {
                        "País": pais,
                        "Grupo": grupo, 
                        "Subcategoría": subcat, 
                        "Métrica": NOMBRES.get(k, k)
                    }
                    for m in meses_ordenados:
                        fila[m] = data_pais.get(m, {}).get(k, {}).get("val", "-")
                    filas.append(fila)
    
    return pd.DataFrame(filas)

def download_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Reporte')
    return output.getvalue()

# ============================================================================
# CSS MEJORADO PARA TABS Y FILTROS
# ============================================================================
st.markdown("""
<style>
    /* Tabs más grandes y más fáciles de clickear */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 25px;
        padding: 0 24px;
        background-color: #f0f2f6;
        border-radius: 8px 8px 0 0;
        font-size: 18px;
        font-weight: 600;
        cursor: pointer;
        width: 100%;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FF2B2B;
        color: white;
    }
    
    /* Contenedor de filtros horizontal con scroll */
    .filter-container {
        background-color: #f0f2f6;
        padding: 12px 16px;
        border-radius: 8px;
        margin-bottom: 16px;
        overflow-x: auto;
        white-space: nowrap;
        display: flex;
        gap: 16px;
        align-items: center;
    }
    
    .filter-container::-webkit-scrollbar {
            
        height: 8px;
    }
    
    .filter-container::-webkit-scrollbar-track {
        background: #e0e0e0;
        border-radius: 4px;
    }
    
    .filter-container::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 4px;
    }
    
    .filter-container::-webkit-scrollbar-thumb:hover {
        background: #555;

            
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# CSS INTEGRADO DASHBOARD VISUAL
# ============================================================================
st.markdown("""
    <style>
    header[data-testid="stHeader"] { background-color: rgba(0,0,0,0) !important; }
    .block-container { padding-top: 0.5rem !important; padding-left: 1rem !important; padding-right: 1rem !important; }
    .group-title { font-size: 10px !important; font-weight: 800; color: #333; margin: 6px 0 2px 0 !important; border-left: 3px solid #FF2B2B; padding-left: 8px; line-height: 1.1; }
    .section-header { font-size: 8px; font-weight: bold; color: #FF2B2B; text-align: center; border-bottom: 1.5px solid #f0f2f6; margin-bottom: 3px; padding-bottom: 1px; text-transform: uppercase; }
    .metric-wrapper { height: 85px !important; margin: 0 !important; padding: 0 !important; display: block !important; }
    .w-box { border-radius: 4px; padding: 4px 6px !important; margin: 0 !important; border: 1px solid #eee; box-shadow: 0 1px 1px rgba(0,0,0,0.01); height: 85px !important; display: flex; flex-direction: column; justify-content: flex-start; overflow: hidden; box-sizing: border-box !important; }
    .box-bus { border-left: 3px solid #3498db; background-color: #f9fcff; }
    .box-health { border-left: 3px solid #9b59b6; background-color: #fbf6ff; }
    .box-exp { border-left: 3px solid #FF748C; background-color: #fff6f8; }
    .box-header { display: flex; align-items: baseline; gap: 4px; flex-shrink: 0; }
    .box-lbl { font-size: 8px; font-weight: 700; color: #555; line-height: 1.0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; flex: 1; }
    .box-val { font-size: 11px; font-weight: 800; color: #111; white-space: nowrap; }
    .star { color: #f1c40f; font-size: 10px; margin-left: 2px; }
    .p-container-new { width: 100%; background-color: #eef; height: 3px; border-radius: 2px; margin: 2px 0; flex-shrink: 0; }
    .bar-red { background-color: #e74c3c; } .bar-yellow { background-color: #f1c40f; } .bar-green { background-color: #2ecc71; } .bar-darkgreen { background-color: #1b5e20; }
    .d-up { font-size: 7px; color: #2ecc71; font-weight: bold; white-space: nowrap; }
    .d-down { font-size: 7px; color: #e74c3c; font-weight: bold; white-space: nowrap; }
    .box-footer { font-size: 6.5px; color: #888; display: flex; flex-direction: column; margin-top: 1px; flex-shrink: 0; line-height: 1.1; gap: 1px; }
    .footer-row { display: flex; justify-content: space-between; align-items: center; whitespace: nowrap; }
    .last-val { font-size: 6.5px; color: #777; font-weight: 600; }
    </style>
    """, unsafe_allow_html=True)

# ============================================================================
# SISTEMA DE TABS
# ============================================================================
tab1, tab2 = st.tabs(["📊 Dashboard Visual", "📋 Vista Tabular"])

# ============================================================================
# TAB 1: DASHBOARD VISUAL (CÓDIGO ORIGINAL COMPLETO)
# ============================================================================
with tab1:
    # --- SIDEBAR CON FILTROS ---
    with st.sidebar:
        st.title("🚀 Fintech Strategy")
        
        # --- FILTRO PAÍS ---
        country_selected = st.selectbox('🌎 País', ['Argentina', 'Uruguay', 'Chile'])
        
        # Obtener datos del país seleccionado
        current_stats = stats_by_country[country_selected]
        
        date_selected = st.selectbox('📅 Fecha', list(current_stats.keys()))
        
        st.markdown("---")
        # --- NUEVO FILTRO SUBCATEGORÍAS ---
        sub_options = ["Grow", "Vendor Wallet", "Collection Solutions", "Vendor Lending", "Advanced Payout", "Rider Lending"]
        f_subcats = st.multiselect("🔍 Filtrar por Subcategoría", sub_options, default=sub_options)

        st.markdown("---")
        st.markdown("**🎨 Categorías**")
        f_bus = st.checkbox("🔵 Business", value=True)
        f_hea = st.checkbox("🟣 Health", value=True)
        f_exp = st.checkbox("💗 Experience", value=True)
        
        st.markdown("---")
        st.markdown("**🚦 Cumplimiento (Target)**")
        show_red = st.checkbox("🔴 Critical (<60%)", value=True)
        show_yellow = st.checkbox("🟡 Warning (60-80%)", value=True)
        show_green = st.checkbox("🟢 Healthy (80-100%)", value=True)
        show_darkgreen = st.checkbox("✅ Over-achieved (>100%)", value=True)

        st.markdown("---")
        st.markdown("**📈 Tendencia MoM**")
        mom_pos = st.checkbox("🔼 MoM Positivo", value=True)
        mom_neg = st.checkbox("🔽 MoM Negativo", value=True)
        
        st.markdown("**📊 Tendencia YoM**")
        yom_pos = st.checkbox("🔼 YoM Positivo", value=True)
        yom_neg = st.checkbox("🔽 YoM Negativo", value=True)
        
        st.markdown("---")
        st.markdown("**⭐ Valores Máximos**")
        show_max = st.checkbox("⭐ Solo máximos", value=False)
        show_non_max = st.checkbox("📊 Solo no máximos", value=False)

    filters = {
        'categories': {'business': f_bus, 'health': f_hea, 'experience': f_exp},
        'status': {'red': show_red, 'yellow': show_yellow, 'green': show_green, 'darkgreen': show_darkgreen},
        'mom': {'pos': mom_pos, 'neg': mom_neg},
        'yom': {'pos': yom_pos, 'neg': yom_neg},
        'subcats': f_subcats,
        'country': country_selected,
        'max': {'show_max': show_max, 'show_non_max': show_non_max}
    }

    # --- RENDER FUNCTION ---
    def render_metric_box(label, key, stats_dict, mes_sel, category="business", suffix_type="", is_currency=False, is_pend=False, filters=None, subcat_name=""):
        # Filtro de Subcategoría
        if filters and subcat_name and subcat_name not in filters['subcats']: return False
        
        # Filtro de Categoría
        if filters and not filters['categories'].get(category, True): return False
        
        data_curr = stats_dict[mes_sel].get(key, {"val":0, "target":1})
        val, target = data_curr["val"], data_curr["target"]
        
        # Calcular si es valor máximo
        all_vals = [m[key]["val"] for m in stats_dict.values() if key in m]
        max_val = max(all_vals) if all_vals else 0
        is_max = val >= max_val and val > 0
        
        # Filtro de Máximos
        if filters and filters['max']['show_max'] and not is_max: return False
        if filters and filters['max']['show_non_max'] and is_max: return False
        
        # Filtro Target
        cumpl = (val / target * 100) if target > 0 else 0
        if cumpl <= 60: s_key = 'red'
        elif cumpl <= 80: s_key = 'yellow'
        elif cumpl <= 100: s_key = 'green'
        else: s_key = 'darkgreen'
        if filters and not filters['status'].get(s_key, True): return False

        # Lógica de Tendencias
        meses = list(stats_dict.keys())
        idx = meses.index(mes_sel)
        diff, has_prev = 0, idx + 1 < len(meses)
        
        if has_prev:
            val_prev = stats_dict[meses[idx+1]][key]["val"]
            diff = val - val_prev
            if not is_pend:
                if diff >= 0 and not filters['mom']['pos']: return False
                if diff < 0 and not filters['mom']['neg']: return False
                if diff >= 0 and not filters['yom']['pos']: return False
                if diff < 0 and not filters['yom']['neg']: return False

        # Renderizado
        p, s = ("", "")
        if is_currency: p, s = ("€", "M")
        elif suffix_type: s = suffix_type
        elif not is_pend: s = "%"

        star_html = f'<span class="star">★</span>' if is_max else ""

        mom_html, yom_html, close_month_html = "", "", ""
        if has_prev:
            close_month_html = f'<span class="last-val">Close month: {p}{val_prev}{s}</span>'
            if not is_pend:
                if diff > 0: mom_html = f'<span class="d-up">MoM ▲+{diff:.1f}</span>'
                elif diff < 0: mom_html = f'<span class="d-down">MoM ▼{diff:.1f}</span>'
                y_cls = "d-up" if diff >= 0 else "d-down"
                y_sgn = "▲+" if diff >= 0 else "▼"
                yom_html = f'<span class="{y_cls}">YoM {y_sgn}{abs(diff):.1f}</span>'

        b_cls = "bar-red" if s_key == 'red' else "bar-yellow" if s_key == 'yellow' else "bar-green" if s_key == 'green' else "bar-darkgreen"
        cat_cls = f"box-{'bus' if category=='business' else ('health' if category=='health' else 'exp')}"

        st.markdown(f"""
        <div class="metric-wrapper">
            <div class="w-box {cat_cls}">
                <div class="box-header"><span class="box-lbl">{label}</span><span class="box-val">{"PEND" if is_pend else f"{p}{val}{s}"}{star_html}</span></div>
                <div class="p-container-new"><div style="width:{min(cumpl,100)}%; height:100%; border-radius:2px;" class="{b_cls}"></div></div>
                <div class="box-footer">
                    <div class="footer-row"><span>Target: {p}{target}{s}</span>{mom_html}</div>
                    <div class="footer-row">{close_month_html}{yom_html}</div>
                    <div class="footer-row"><span style="font-style:italic;">Maximum: {p}{max_val}{s}</span></div>
                </div>
            </div>
        </div>""", unsafe_allow_html=True)
        
        return True  # Se renderizó correctamente

    # --- LAYOUT DASHBOARD ---

    # 1. GROW SECTION
    if "Grow" in filters['subcats']:
        m_cols = st.columns([8, 2], gap="small")
        with m_cols[0]:
            st.markdown('<div class="section-header">📈 GROW OUR PROFIT</div>', unsafe_allow_html=True)
            gtm = st.columns(7)
            labels_gtm = ["Vendor Lending", "Rider Lending", "Advanced Payout", "Vendor Wallet", "In-Store", "Vendor Insurance", "Rider Insurance"]
            for i, lbl in enumerate(labels_gtm):
                with gtm[i]:
                    st.markdown(f"<div style='font-size:7px; text-align:center;'>{lbl}</div><div style='height:3px; background-color:#eee; border-radius:2px;'><div style='height:100%; background-color:#1E88E5; width:60%;'></div></div><div style='font-size:8px; font-weight:bold; text-align:center;'>9/15</div>", unsafe_allow_html=True)
        
        with m_cols[1]:
            st.markdown('<div class="section-header">💰 P&L</div>', unsafe_allow_html=True)
            c1, c2 = st.columns(2); c1.metric("GP", "€18.2M"); c2.metric("AEBITDA", "€-1.2M")

    # 2. LENDING PERFORMANCE
    st.markdown('<div class="group-title">🏦 LENDING PERFORMANCE</div>', unsafe_allow_html=True)

    sections = [
        ("🏪 VENDOR LENDING (8)", [("Penetration","vl_pen","business","%"), ("Portfolio","vl_port","business","€"), ("Default","vl_def","business","%"), ("Take Rate","vl_take","business","%"), ("Adoption","vl_adop","health","%"), ("Simulator Acc.","vl_sim","health","%"), ("CVR","vl_cvr","experience","%"), ("CTR","vl_ctr","experience","%")], "Vendor Lending"),
        ("💸 ADVANCE PAYOUTS (7)", [("Penetration","ap_pen","business","%"), ("Origination","ap_orig","business","€"), ("Repeat","ap_rep","business","%"), ("CSAT","ap_csat","experience",""), ("CVR","ap_cvr","experience","%"), ("CTR","ap_ctr","experience","%")], "Advanced Payout"),
        ("🚲 RIDER LENDING (6)", [("Penetration","rl_pen","business","%"), ("Portfolio","rl_port","business","€"), ("Default","rl_def","business","%"), ("Reach","rl_total","business","%"), ("Moto. loans","rl_moto","health",""), ("CSAT","rl_csat","experience",""), ("CVR","rl_cvr","experience","%")], "Rider Lending")
    ]

    active_sections = [s for s in sections if s[2] in filters['subcats']]
    num_active = len(active_sections)

    if num_active > 0:
        l_cols = st.columns(num_active, gap="small")
        
        col_idx = 0
        for title, metrics, s_name in sections:
            if s_name in filters['subcats']:
                with l_cols[col_idx]:
                    st.markdown(f'<div class="section-header">{title}</div>', unsafe_allow_html=True)
                    
                    visible_metrics = []
                    for m in metrics:
                        if m[0]:
                            data_curr = current_stats[date_selected].get(m[1], {"val":0, "target":1})
                            val, target = data_curr["val"], data_curr["target"]
                            cumpl = (val / target * 100) if target > 0 else 0
                            
                            if filters['categories'].get(m[2], True):
                                if cumpl <= 60 and filters['status']['red']:
                                    visible_metrics.append(m)
                                elif cumpl <= 80 and filters['status']['yellow']:
                                    visible_metrics.append(m)
                                elif cumpl <= 100 and filters['status']['green']:
                                    visible_metrics.append(m)
                                elif cumpl > 100 and filters['status']['darkgreen']:
                                    visible_metrics.append(m)
                    
                    if visible_metrics:
                        sub_cols = st.columns(4)
                        for i, m in enumerate(visible_metrics):
                            with sub_cols[i % 4]:
                                render_metric_box(m[0], m[1], current_stats, date_selected, m[2], m[3], (m[3]=="€"), False, filters, s_name)
                
                col_idx += 1

    # 3. ECOSYSTEM
    st.markdown('<div class="group-title">💳 ECOSYSTEM: VENDOR WALLET & COLLECTION SOLUTIONS</div>', unsafe_allow_html=True)

    show_wallet = "Vendor Wallet" in filters['subcats']
    show_collections = "Collection Solutions" in filters['subcats']

    if show_wallet and show_collections:
        hc1, hc2 = st.columns([1, 1], gap="small")
    elif show_wallet:
        hc1 = st.columns(1)[0]
        hc2 = None
    elif show_collections:
        hc1 = None
        hc2 = st.columns(1)[0]
    else:
        hc1 = hc2 = None

    if show_wallet and hc1:
        with hc1:
            st.markdown('<div class="section-header">🏪 VENDOR WALLET</div>', unsafe_allow_html=True)

    if show_collections and hc2:
        with hc2:
            st.markdown('<div class="section-header">📥 COLLECTION SOLUTIONS</div>', unsafe_allow_html=True)

    w_full = [
        ("Penetration", "pen", "business", False), ("Not W. to self", "ret", "business", False), ("Avg Balance", "avg_bal", "business", True),
        ("Wallet TPV", "wallet_tpv", "business", True), ("Wallet mau", "wallet_mau", "business", False), ("PSP Mig.", "pend_psp", "business", False, True),
        ("Card Succ", "card_succ", "health", False), ("Card TPV", "precard_tpv", "health", True), ("Card TPN", "precard_tpn", "health", False),
        ("Util TPV", "utility_tpv", "health", True), ("Util TPN", "utility_tpn", "health", False), ("Util Succ", "util_succ", "health", False),
        ("NPS", "nps", "experience", False), ("Onboard", "ces", "experience", False), ("CTR", "ctr", "experience", False)
    ]
    c_full = [
        ("Vendors", "coll_vendors", "business", "K"), ("TPN", "coll_tpn", "business", "K"), ("TPV", "coll_tpv", "business", "€"), ("Platf. Ratio", "coll_ratio", "business", "%"),
        ("Success Rate", "coll_succ", "health", "%"), ("Inc. Loan", "coll_inc_loan", "health", "x"), ("Act Devices", "coll_act_dev", "health", "%"), ("CBKr ", "coll_cbk", "health", "%"),
        ("CSAT", "coll_csat", "experience", ""), ("CTR", "coll_csat", "experience", ""), ("TTFT", "coll_ttft", "experience", "d"), ("Take Rate", "coll_take", "experience", "%")
    ]

    total_cols = 0
    if show_wallet: total_cols += 6
    if show_collections: total_cols += 6

    if total_cols > 0:
        for row in range(3):
            row_cols = st.columns(total_cols, gap="small")
            col_offset = 0
            
            if show_wallet:
                for i in range(6):
                    w_idx = row * 6 + i
                    if w_idx < len(w_full):
                        with row_cols[col_offset + i]:
                            render_metric_box(w_full[w_idx][0], w_full[w_idx][1], current_stats, date_selected, w_full[w_idx][2], "", w_full[w_idx][3], w_full[w_idx][4] if len(w_full[w_idx]) > 4 else False, filters, "Vendor Wallet")
                col_offset += 6
            
            if show_collections:
                for i in range(6):
                    c_idx = row * 6 + i
                    if c_idx < len(c_full):
                        with row_cols[col_offset + i]:
                            render_metric_box(c_full[c_idx][0], c_full[c_idx][1], current_stats, date_selected, c_full[c_idx][2], c_full[c_idx][3], (c_full[c_idx][3]=="€"), False, filters, "Collection Solutions")

# ============================================================================
# TAB 2: VISTA TABULAR (MEJORADA CON MULTI-PAÍS Y FILTROS HORIZONTALES)
# ============================================================================
with tab2:
    st.title("📊 Vista Tabular Completa - Fintech Strategy")
    
    # CONTENEDOR DE FILTROS EN TIRA HORIZONTAL
    st.markdown('<div class="filter-container">', unsafe_allow_html=True)
    
    # Crear 4 columnas para los filtros en horizontal
    filter_cols = st.columns([2, 2, 3, 1])
    
    with filter_cols[0]:
        # Selector múltiple de países
        paises_tabla = st.multiselect(
            "🌎 País(es)", 
            list(stats_by_country.keys()), 
            default=['Argentina'],
            key="paises_tabla"
        )
    
    # Obtener todos los meses disponibles de todos los países seleccionados
    all_meses = set()
    for pais in paises_tabla:
        all_meses.update(stats_by_country[pais].keys())
    meses_disponibles = list(all_meses)
    
    # Generar DataFrame con múltiples países
    if paises_tabla:
        df_full = generar_df(paises_tabla, meses_disponibles)
        
        with filter_cols[1]:
            grupo_f = st.multiselect(
                "🔹 Vertical", 
                ["LENDING", "WALLET"], 
                default=["LENDING", "WALLET"], 
                key="grupo_tabla"
            )
        
        subcategorias_disponibles = df_full[df_full["Grupo"].isin(grupo_f)]["Subcategoría"].unique()
        
        with filter_cols[2]:
            sub_f = st.multiselect(
                "🔸 Subcategoría", 
                options=subcategorias_disponibles, 
                default=list(subcategorias_disponibles), 
                key="sub_tabla"
            )
        
        with filter_cols[3]:
            buscar = st.text_input("🔍 Buscar Métrica", key="buscar_tabla")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # APLICACIÓN FINAL DE FILTROS
    if paises_tabla:
        df_final = df_full[
            (df_full["Grupo"].isin(grupo_f)) & 
            (df_full["Subcategoría"].isin(sub_f))
        ]
        
        if buscar:
            df_final = df_final[df_final["Métrica"].str.contains(buscar, case=False)]
        
        # Mostrar Tabla
        st.dataframe(df_final, use_container_width=True, height=750, hide_index=True)
        
        # BOTÓN EXCEL
        paises_str = "_".join(paises_tabla)
        st.download_button(
            label="📥 Descargar Reporte en Excel (.xlsx)",
            data=download_excel(df_final),
            file_name=f'Reporte_{paises_str}.xlsx',
            mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    else:
        st.warning("⚠️ Selecciona al menos un país para ver los datos.")