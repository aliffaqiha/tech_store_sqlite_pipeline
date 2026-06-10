import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Executive Analytics", layout="wide")

# CSS
st.markdown("""
    <style>
    .metric-card { background-color: #f8f9fa; padding: 20px; border-radius: 10px; border-left: 5px solid #007bff; }
    .stButton>button { width: 100%; border-radius: 5px; font-weight: bold; border: 1px solid #dee2e6; }
    </style>
""", unsafe_allow_html=True)

DB_NAME = "simulasi_toko.db"

def fetch_data(query):
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

st.title("Business Intelligence Overview")

# Header & Refresh Control
col_btn, _ = st.columns([1, 6])
with col_btn:
    if st.button("🔄 Refresh Analysis"):
        st.rerun()

try:
    # DATA AGREGASI

    # 1. Kategori & Revenue
    df_cat = fetch_data("SELECT kategori, SUM(total_bayar) as rev, SUM(jumlah_beli) as units FROM transaksi_elektronik WHERE status_transaksi = 'Selesai' GROUP BY kategori")
    # 2. Regional Performance
    df_reg = fetch_data("SELECT daerah, SUM(total_bayar) as gmv FROM transaksi_elektronik WHERE status_transaksi = 'Selesai' GROUP BY daerah")
    # 3. Time Series Trend
    df_trend = fetch_data("SELECT SUBSTR(waktu_transaksi, 1, 10) as date, SUM(total_bayar) as daily_rev FROM transaksi_elektronik WHERE status_transaksi = 'Selesai' GROUP BY date ORDER BY date")
    # 4. Status Performance
    df_status = fetch_data("SELECT status_transaksi, COUNT(*) as count FROM transaksi_elektronik GROUP BY status_transaksi")
    
    # KPI CALCULATIONS
    total_rev = df_cat['rev'].sum()
    total_units = df_cat['units'].sum()
    aov = total_rev / df_cat['units'].sum()
    success_rate = (df_status.loc[df_status['status_transaksi']=='Selesai', 'count'].values[0] / df_status['count'].sum()) * 100

    # KPI ROW
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total GMV", f"Rp{total_rev/1e9:.2f}B")
    k2.metric("Total Volume", f"{total_units:,} Items")
    k3.metric("Success Rate", f"{success_rate:.1f}%")
    k4.metric("Avg Order Value", f"Rp{aov/1e6:.1f}M")

    st.markdown("---")

    # TREND & STATUS
    c1, c2 = st.columns([2, 1])
    with c1:
        st.subheader("Revenue Velocity (Time-Series)")
        fig_trend = px.line(df_trend, x='date', y='daily_rev', markers=True, template="plotly_dark", color_discrete_sequence=['#00cc96'])
        fig_trend.update_layout(margin=dict(t=20, b=0, l=0, r=0))
        st.plotly_chart(fig_trend, use_container_width=True)
        
    with c2:
        st.subheader("Fulfillment Status")
        fig_donat = px.pie(df_status, values='count', names='status_transaksi', hole=0.7, template="plotly_dark")
        fig_donat.update_layout(showlegend=True, margin=dict(t=20, b=0, l=0, r=0))
        st.plotly_chart(fig_donat, use_container_width=True)

    # CATEGORY & REGIONAL
    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Category Performance")
        fig_bar = px.bar(df_cat, x='rev', y='kategori', orientation='h', color='rev', template="plotly_dark", color_continuous_scale='Blues')
        fig_bar.update_layout(yaxis={'categoryorder': 'total ascending'}, margin=dict(t=20, b=0, l=0, r=0))
        st.plotly_chart(fig_bar, use_container_width=True)

    with c4:
        st.subheader("Regional Dominance")
        fig_map = px.treemap(df_reg, path=['daerah'], values='gmv', template="plotly_dark")
        fig_map.update_layout(margin=dict(t=20, b=0, l=0, r=0))
        st.plotly_chart(fig_map, use_container_width=True)

except Exception:
    st.warning("Database sedang diproses atau kosong. Pastikan generator sudah di-*run*.")