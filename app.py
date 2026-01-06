import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# --- 1. KONFIGURASI HALAMAN & TEMA ---
st.set_page_config(
    page_title="HR Analytics - Live Dashboard",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS INJECTION (Meniru Style HTML Reference) ---
st.markdown("""
<style>
    /* Import Font Plus Jakarta Sans */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Background Utama Gelap #0B1120 */
    .stApp {
        background-color: #0B1120;
        background-image: radial-gradient(circle at 10% 10%, rgba(99, 102, 241, 0.05) 0%, transparent 40%);
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(21, 30, 50, 0.9);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    /* Glassmorphism Cards for Metrics */
    div[data-testid="metric-container"] {
        background: rgba(21, 30, 50, 0.6);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        padding: 20px;
        border-radius: 12px;
        color: white;
        transition: transform 0.2s;
    }
    
    div[data-testid="metric-container"]:hover {
        border-color: rgba(99, 102, 241, 0.4);
        transform: translateY(-2px);
    }

    div[data-testid="metric-container"] label {
        color: #94a3b8 !important; /* Slate-400 */
        font-size: 0.8rem !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #f8fafc !important; /* White */
        font-weight: 700;
    }

    /* Custom Headers */
    h1, h2, h3 {
        color: white !important;
    }
    
    /* Remove default streamlit margins */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
</style>
""", unsafe_allow_html=True)

# --- 2. LOAD DATA ---
@st.cache_data
def load_data():
    try:
        # Coba load file dengan prediksi
        df = pd.read_csv('Employee_With_Predictions.csv')
        return df
    except FileNotFoundError:
        # Fallback jika file prediksi belum ada (misal fresh install)
        # Sebaiknya user mengupload file yang benar
        return None

df = load_data()

if df is None:
    st.error("⚠️ File 'Employee_With_Predictions.csv' tidak ditemukan. Harap upload file CSV ke folder proyek.")
    st.stop()

# --- 3. SIDEBAR (NAVIGASI & FILTER) ---
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/business-building.png", width=64)
    st.markdown("<h2 style='margin-top:0;'>HR Analytics</h2>", unsafe_allow_html=True)
    st.caption("Sistem Manajemen Retensi Karyawan")

    st.markdown("---")

    menu = st.radio(
        "Navigasi Utama",
        ["Dashboard & Analisis", "Data Karyawan", "Model Prediksi (ML)"],
        label_visibility="collapsed"
    )

    st.markdown("---")

    # Inisialisasi Filter (Default All)
    selected_year = 'All'
    selected_city = 'All'
    selected_tier = 'All'
    selected_edu = 'All'

    # Filter hanya muncul di Dashboard & Data Karyawan
    if menu != "Model Prediksi (ML)":
        st.markdown("<div style='color:#34d399; font-weight:600; font-size:0.8rem; margin-bottom:10px;'>FILTER DATA</div>", unsafe_allow_html=True)

        # Filter Tahun
        years = ['All'] + sorted(df['JoiningYear'].unique().tolist())
        selected_year = st.selectbox("Tahun Masuk", years)

        # Filter Kota
        cities = ['All'] + sorted(df['City'].unique().tolist())
        selected_city = st.selectbox("Kota Penempatan", cities)

        # Filter Tier
        tiers = ['All'] + sorted(df['PaymentTier'].unique().tolist())
        selected_tier = st.selectbox("Payment Tier", tiers)

        # Filter Pendidikan
        edus = ['All'] + sorted(df['Education'].unique().tolist())
        selected_edu = st.selectbox("Pendidikan", edus)

# --- FILTERING LOGIC ---
df_filtered = df.copy()
if selected_year != 'All':
    df_filtered = df_filtered[df_filtered['JoiningYear'] == selected_year]
if selected_city != 'All':
    df_filtered = df_filtered[df_filtered['City'] == selected_city]
if selected_tier != 'All':
    df_filtered = df_filtered[df_filtered['PaymentTier'] == selected_tier]
if selected_edu != 'All':
    df_filtered = df_filtered[df_filtered['Education'] == selected_edu]


# --- 4. HALAMAN DASHBOARD ---
if menu == "Dashboard & Analisis":
    st.markdown("<h1 style='font-size: 2rem;'>📊 Ringkasan Eksekutif</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#94a3b8; margin-top:-15px;'>Analisis faktor retensi secara real-time berdasarkan data historis.</p>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # --- KPI CARDS ---
    total_emp = len(df_filtered)
    resign_count = len(df_filtered[df_filtered['LeaveOrNot'] == 1])
    attrition_rate = (resign_count / total_emp * 100) if total_emp > 0 else 0
    bench_count = len(df_filtered[df_filtered['EverBenched'] == 'Yes'])
    bench_rate = (bench_count / total_emp * 100) if total_emp > 0 else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Karyawan", f"{total_emp:,}")
    col2.metric("Turnover Rate", f"{attrition_rate:.1f}%", delta="Target < 10%", delta_color="inverse")
    col3.metric("Resiko Bench", f"{bench_rate:.1f}%", "Cadangan")

    # Hitung Faktor Dominan Sederhana untuk KPI
    if total_emp > 0:
        dom_factor = "Data Terlalu Sedikit"
        # Cek korelasi sederhana pada data terfilter
        corrs = {
            'Tier': abs(df_filtered['PaymentTier'].corr(df_filtered['LeaveOrNot'])),
            'Age': abs(df_filtered['Age'].corr(df_filtered['LeaveOrNot'])),
            'Year': abs(df_filtered['JoiningYear'].corr(df_filtered['LeaveOrNot']))
        }
        # Hapus NaN jika varians 0
        corrs = {k: v for k, v in corrs.items() if not pd.isna(v)}
        if corrs:
            dom_factor = max(corrs, key=corrs.get)

        col4.metric("Faktor Dominan", dom_factor, "Korelasi Tertinggi")
    else:
        col4.metric("Faktor Dominan", "--")

    st.markdown("---")

    # --- ROW 1: IMPACT SCORE & TREND ---
    c_left, c_right = st.columns([1.5, 2.5])

    with c_left:
        st.subheader("⚡ Real-Time Impact Score")
        st.caption("Faktor apa yang paling membedakan karyawan 'Resign' vs 'Stay' pada data saat ini?")

        if total_emp > 5:
            leavers = df_filtered[df_filtered['LeaveOrNot'] == 1]
            stayers = df_filtered[df_filtered['LeaveOrNot'] == 0]

            if not leavers.empty and not stayers.empty:
                # Logika Python meniru JS 'calculateDynamicImportance'
                # 1. Age (Diff Mean * Multiplier)
                diff_age = abs(leavers['Age'].mean() - stayers['Age'].mean()) * 2.5

                # 2. Tier (Diff Mean * Multiplier)
                diff_tier = abs(leavers['PaymentTier'].mean() - stayers['PaymentTier'].mean()) * 10

                # 3. Year (Diff Mean - hanya jika tahun tidak difilter menjadi 1 nilai)
                if selected_year == 'All':
                    diff_year = abs(leavers['JoiningYear'].mean() - stayers['JoiningYear'].mean()) * 30
                else:
                    diff_year = 0 # Jika filter tahun aktif, tahun bukan pembeda lagi

                # 4. Bench (Diff Proportion)
                b_l = len(leavers[leavers['EverBenched']=='Yes'])/len(leavers)
                b_s = len(stayers[stayers['EverBenched']=='Yes'])/len(stayers)
                diff_bench = abs(b_l - b_s) * 10

                # Dataframe untuk plot
                imp_data = pd.DataFrame({
                    'Faktor': ['Usia', 'Payment Tier', 'Tahun Masuk', 'Status Bench'],
                    'Score': [diff_age, diff_tier, diff_year, diff_bench]
                }).sort_values('Score', ascending=True)

                fig_imp = px.bar(imp_data, x='Score', y='Faktor', orientation='h',
                                 color='Score', color_continuous_scale=['#6366f1', '#ec4899'])
                fig_imp.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                                      font_color="white", margin=dict(l=0,r=0,t=0,b=0),
                                      xaxis=dict(visible=False), yaxis=dict(showgrid=False))
                fig_imp.update_traces(showlegend=False)
                st.plotly_chart(fig_imp, use_container_width=True)
            else:
                st.info("Data tidak cukup variatif (salah satu kelompok kosong).")
        else:
            st.warning("Data terlalu sedikit untuk analisis.")

    with c_right:
        st.subheader("📈 Tren Historis (2012-2018)")
        # LOGIKA CERDAS: Gunakan dataset yang MENGABAIKAN filter tahun untuk melihat tren
        df_trend_context = df.copy()
        # Terapkan filter lain, tapi JANGAN terapkan filter tahun
        if selected_city != 'All': df_trend_context = df_trend_context[df_trend_context['City'] == selected_city]
        if selected_tier != 'All': df_trend_context = df_trend_context[df_trend_context['PaymentTier'] == selected_tier]
        if selected_edu != 'All': df_trend_context = df_trend_context[df_trend_context['Education'] == selected_edu]

        trend_agg = df_trend_context.groupby(['JoiningYear', 'LeaveOrNot']).size().reset_index(name='Count')
        trend_agg['Status'] = trend_agg['LeaveOrNot'].map({0: 'Stay', 1: 'Resign'})

        fig_trend = px.line(trend_agg, x='JoiningYear', y='Count', color='Status',
                            color_discrete_map={'Stay': '#6366f1', 'Resign': '#ef4444'},
                            markers=True)

        # Tambahkan Highlight Garis Vertikal jika tahun dipilih
        if selected_year != 'All':
            fig_trend.add_vline(x=selected_year, line_width=2, line_dash="dash", line_color="white",
                                annotation_text="Tahun Terpilih", annotation_position="top right")

        fig_trend.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="white",
                                xaxis=dict(showgrid=False), yaxis=dict(gridcolor='rgba(255,255,255,0.1)'))
        st.plotly_chart(fig_trend, use_container_width=True)

    # --- ROW 2: CONTEXTUAL CHARTS ---
    st.markdown("<br>", unsafe_allow_html=True)
    col_a, col_b = st.columns(2)

    with col_a:
        # LOGIKA CERDAS: Jika Kota difilter, tampilkan Tier Gaji. Jika tidak, tampilkan Kota.
        if selected_city == 'All':
            st.subheader("📍 Tingkat Resign per Kota")
            city_data = df_filtered.groupby('City')['LeaveOrNot'].mean().reset_index()
            city_data['Rate'] = city_data['LeaveOrNot'] * 100
            fig_a = px.bar(city_data, x='City', y='Rate', color='Rate', color_continuous_scale='Reds',
                           labels={'Rate': 'Resign Rate (%)'})
        else:
            st.subheader(f"💰 Komposisi Tier Gaji di {selected_city}")
            tier_counts = df_filtered['PaymentTier'].value_counts().reset_index()
            tier_counts.columns = ['Tier', 'Jumlah']
            fig_a = px.pie(tier_counts, values='Jumlah', names='Tier', hole=0.5,
                           color_discrete_sequence=px.colors.sequential.RdBu)

        fig_a.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="white")
        st.plotly_chart(fig_a, use_container_width=True)

    with col_b:
        # LOGIKA CERDAS: Jika Pendidikan difilter, tampilkan Gender. Jika tidak, tampilkan Pendidikan.
        if selected_edu == 'All':
            st.subheader("🎓 Pendidikan & Status")
            edu_agg = df_filtered.groupby(['Education', 'LeaveOrNot']).size().reset_index(name='Count')
            edu_agg['Status'] = edu_agg['LeaveOrNot'].map({0: 'Stay', 1: 'Resign'})
            fig_b = px.sunburst(edu_agg, path=['Education', 'Status'], values='Count',
                                color='Status', color_discrete_map={'Stay': '#6366f1', 'Resign': '#ef4444'})
        else:
            st.subheader(f"👥 Demografi Gender ({selected_edu})")
            gen_agg = df_filtered.groupby(['Gender', 'LeaveOrNot']).size().reset_index(name='Count')
            gen_agg['Status'] = gen_agg['LeaveOrNot'].map({0: 'Stay', 1: 'Resign'})
            fig_b = px.bar(gen_agg, x='Gender', y='Count', color='Status', barmode='group',
                           color_discrete_map={'Stay': '#6366f1', 'Resign': '#ef4444'})

        fig_b.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font_color="white")
        st.plotly_chart(fig_b, use_container_width=True)


# --- 5. HALAMAN DATASET ---
elif menu == "Data Karyawan":
    st.title("📂 Database Karyawan")

    col_search, col_dl = st.columns([3, 1])
    with col_search:
        search_term = st.text_input("🔍 Cari (Kota, Pendidikan, atau Gender)", placeholder="Ketik kata kunci...")
    with col_dl:
        st.markdown("<br>", unsafe_allow_html=True) # Spacer
        csv = df_filtered.to_csv(index=False).encode('utf-8')
        st.download_button("⬇️ Unduh CSV", data=csv, file_name="data_filtered.csv", mime="text/csv", type="primary")

    if search_term:
        mask = (
                df_filtered['City'].str.contains(search_term, case=False) |
                df_filtered['Education'].str.contains(search_term, case=False) |
                df_filtered['Gender'].str.contains(search_term, case=False)
        )
        df_display = df_filtered[mask]
    else:
        df_display = df_filtered

    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "LeaveOrNot": st.column_config.CheckboxColumn("Resign?", disabled=True),
            "PaymentTier": st.column_config.NumberColumn("Tier", format="%d"),
            "JoiningYear": st.column_config.NumberColumn("Tahun", format="%d")
        }
    )
    st.caption(f"Menampilkan {len(df_display)} baris data.")


# --- 6. HALAMAN PREDIKSI (ML SIMULATOR) ---
elif menu == "Model Prediksi (ML)":
    st.title("🤖 Kalkulator Risiko Retensi")
    st.markdown("Simulasi prediksi risiko turnover berdasarkan parameter karyawan (Mockup Random Forest).")

    col_input, col_res = st.columns([1, 1])

    with col_input:
        with st.form("pred_form"):
            st.subheader("Parameter Input")
            c1, c2 = st.columns(2)
            with c1:
                p_year = st.selectbox("Tahun Masuk", [2012, 2013, 2014, 2015, 2016, 2017, 2018], index=6)
                p_tier = st.radio("Payment Tier", [1, 2, 3], horizontal=True, index=2)
                p_edu = st.selectbox("Pendidikan", ["Bachelors", "Masters", "PHD"])
            with c2:
                p_age = st.slider("Usia", 20, 60, 25)
                p_city = st.selectbox("Kota", ["Bangalore", "Pune", "New Delhi"])
                p_bench = st.checkbox("Pernah Cadangan (Bench)?")

            submitted = st.form_submit_button("Hitung Prediksi", type="primary", use_container_width=True)

    with col_res:
        if submitted:
            # --- LOGIKA SIMULASI MODEL (Rule Based) ---
            score = 10

            # Logika sesuai Insight PDF
            if p_year == 2018: score += 40
            elif p_year == 2017: score += 20

            if p_tier == 3: score += 25
            elif p_tier == 2: score += 10

            if p_age < 26: score += 15
            elif p_age > 40: score -= 5

            if p_bench: score += 10
            if p_city == 'Pune': score += 5

            final_score = min(max(score, 5), 98)

            # Tampilkan Hasil Gauge Chart
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = final_score,
                title = {'text': "Probabilitas Resign (%)", 'font': {'size': 20, 'color': 'white'}},
                number = {'font': {'color': 'white'}},
                gauge = {
                    'axis': {'range': [0, 100], 'tickcolor': "white"},
                    'bar': {'color': "#ef4444" if final_score > 50 else "#10b981"},
                    'steps': [
                        {'range': [0, 40], 'color': "rgba(16, 185, 129, 0.2)"},
                        {'range': [40, 70], 'color': "rgba(234, 179, 8, 0.2)"},
                        {'range': [70, 100], 'color': "rgba(239, 68, 68, 0.2)"}
                    ],
                    'threshold': {'line': {'color': "white", 'width': 4}, 'thickness': 0.75, 'value': final_score}
                }
            ))
            fig_gauge.update_layout(height=300, margin=dict(l=20,r=20,t=40,b=20), paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_gauge, use_container_width=True)

            if final_score > 70:
                st.error("🚨 **RISIKO TINGGI**: Karyawan berpotensi besar untuk keluar.")
            elif final_score > 40:
                st.warning("⚠️ **RISIKO SEDANG**: Perlu pemantauan.")
            else:
                st.success("✅ **AMAN**: Karyawan diprediksi loyal.")
        else:
            st.info("👈 Masukkan data di formulir kiri untuk melihat hasil prediksi.")