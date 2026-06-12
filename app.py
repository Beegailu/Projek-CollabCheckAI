"""
CollabCheck AI — Collaborative Fairness Auditor
Single-file Streamlit application.

Run with:  streamlit run app.py
Requires:  pip install streamlit pandas plotly
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from io import StringIO

# ─────────────────────────────────────────────
# 0. PAGE CONFIG & CUSTOM CSS
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="CollabCheck AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Hide default Streamlit branding ── */
#MainMenu {visibility: hidden;}
footer    {visibility: hidden;}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f0c29 0%, #1a1a40 50%, #24243e 100%);
    color: #e0e0e0;
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] label {
    color: #f0f0f0 !important;
}

/* ── Card container ── */
.card {
    background: linear-gradient(135deg, rgba(255,255,255,0.06) 0%, rgba(255,255,255,0.02) 100%);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 16px;
    backdrop-filter: blur(12px);
    box-shadow: 0 4px 24px rgba(0,0,0,0.12);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(0,0,0,0.18);
}

/* ── Metric cards ── */
.metric-big {
    text-align: center;
    padding: 28px 16px;
}
.metric-big .value {
    font-size: 3.2rem;
    font-weight: 800;
    line-height: 1.1;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.metric-big .label {
    font-size: 0.85rem;
    font-weight: 500;
    color: #888;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-top: 6px;
}

/* ── Status badges ── */
.badge {
    display: inline-block;
    padding: 5px 14px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.3px;
}
.badge-green  { background: rgba(16,185,129,0.15); color: #10b981; border: 1px solid rgba(16,185,129,0.3); }
.badge-yellow { background: rgba(245,158,11,0.15); color: #f59e0b; border: 1px solid rgba(245,158,11,0.3); }
.badge-red    { background: rgba(239,68,68,0.15);  color: #ef4444; border: 1px solid rgba(239,68,68,0.3);  }
.badge-blue   { background: rgba(59,130,246,0.15); color: #3b82f6; border: 1px solid rgba(59,130,246,0.3); }

/* ── Section titles ── */
.section-title {
    font-size: 1.35rem;
    font-weight: 700;
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.section-sub {
    font-size: 0.85rem;
    color: #888;
    margin-bottom: 18px;
}

/* ── AI Insight card ── */
.insight-card {
    background: linear-gradient(135deg, rgba(102,126,234,0.08) 0%, rgba(118,75,162,0.06) 100%);
    border: 1px solid rgba(102,126,234,0.18);
    border-radius: 14px;
    padding: 20px 24px;
    margin-bottom: 12px;
}
.insight-card h4 {
    margin: 0 0 8px 0;
    font-weight: 700;
}
.insight-card p {
    margin: 0;
    font-size: 0.92rem;
    line-height: 1.65;
    color: #ccc;
}

/* ── Header hero ── */
.hero {
    text-align: center;
    padding: 16px 0 8px 0;
}
.hero h1 {
    font-size: 2.4rem;
    font-weight: 900;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 4px;
}
.hero p {
    color: #888;
    font-size: 1rem;
    margin-top: 0;
}

/* ── Divider ── */
.divider {
    height: 1px;
    background: linear-gradient(90deg, transparent 0%, rgba(102,126,234,0.3) 50%, transparent 100%);
    margin: 28px 0;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# 1. DUMMY DATA GENERATOR
# ─────────────────────────────────────────────
def generate_dummy_data() -> pd.DataFrame:
    """Generate a realistic dummy dataset for demonstration."""
    np.random.seed(42)
    deadline = datetime(2026, 6, 12, 23, 59, 59)
    project_start = deadline - timedelta(days=14)

    records: list[dict] = []

    # --- Budi: consistent & substantial contributor ---
    for day_offset in range(0, 14):
        n_tasks = np.random.randint(2, 5)
        for _ in range(n_tasks):
            ts = project_start + timedelta(
                days=day_offset,
                hours=np.random.randint(8, 22),
                minutes=np.random.randint(0, 60),
            )
            activity = np.random.choice([
                "Coding modul autentikasi", "Analisis kebutuhan sistem",
                "Implementasi API endpoint", "Desain arsitektur database",
                "Pengujian unit testing", "Riset referensi jurnal",
                "Metodologi penelitian", "Coding modul dashboard",
            ])
            chars = np.random.randint(400, 1800)
            records.append({"Nama Anggota": "Budi", "Timestamp": ts,
                            "Aktivitas": activity, "Jumlah Karakter": chars})

    # --- Citi: moderate & stable contributor ---
    for day_offset in range(0, 14):
        n_tasks = np.random.randint(1, 4)
        for _ in range(n_tasks):
            ts = project_start + timedelta(
                days=day_offset,
                hours=np.random.randint(9, 21),
                minutes=np.random.randint(0, 60),
            )
            activity = np.random.choice([
                "Kesimpulan bab 3", "Menulis paragraf pendahuluan",
                "Edit daftar pustaka", "Analisis data hasil survei",
                "Revisi format tabel", "Coding helper function",
                "Penulisan landasan teori",
            ])
            chars = np.random.randint(200, 1000)
            records.append({"Nama Anggota": "Citi", "Timestamp": ts,
                            "Aktivitas": activity, "Jumlah Karakter": chars})

    # --- Agus: SKS crammer — most work in the last 24 hours ---
    # A few tiny early contributions so they appear on the timeline
    for day_offset in [1, 5, 9]:
        ts = project_start + timedelta(
            days=day_offset,
            hours=np.random.randint(20, 23),
            minutes=np.random.randint(0, 60),
        )
        records.append({"Nama Anggota": "Agus", "Timestamp": ts,
                        "Aktivitas": "Format halaman judul",
                        "Jumlah Karakter": np.random.randint(50, 150)})
    # Massive last-24h push
    for _ in range(18):
        ts = deadline - timedelta(
            hours=np.random.randint(1, 23),
            minutes=np.random.randint(0, 60),
        )
        activity = np.random.choice([
            "Coding fitur ekspor PDF", "Kejar deadline — coding controller",
            "Implementasi fitur pencarian", "Coding validasi form",
            "Analisis log error", "Desain halaman laporan",
        ])
        chars = np.random.randint(500, 2200)
        records.append({"Nama Anggota": "Agus", "Timestamp": ts,
                        "Aktivitas": activity, "Jumlah Karakter": chars})

    # --- Dewi: free-rider — low contribution, low quality ---
    for day_offset in [2, 6, 10, 13]:
        ts = project_start + timedelta(
            days=day_offset,
            hours=np.random.randint(14, 18),
            minutes=np.random.randint(0, 60),
        )
        activity = np.random.choice([
            "Perbaikan typo abstrak", "Ganti spasi paragraf",
            "Format margin halaman", "Perbaikan typo daftar isi",
            "Ubah layout header",
        ])
        chars = np.random.randint(20, 120)
        records.append({"Nama Anggota": "Dewi", "Timestamp": ts,
                        "Aktivitas": activity, "Jumlah Karakter": chars})

    df = pd.DataFrame(records)
    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    df = df.sort_values("Timestamp").reset_index(drop=True)
    return df


# ─────────────────────────────────────────────
# 2. CORE LOGIC
# ─────────────────────────────────────────────
SUBSTANTIAL_KEYWORDS = [
    "analisis", "kesimpulan", "metodologi", "coding", "desain",
    "riset", "implementasi", "pengujian", "arsitektur", "penulisan",
    "landasan", "penelitian",
]
LOW_VALUE_KEYWORDS = [
    "typo", "spasi", "format", "perbaikan", "layout", "margin",
]

WEIGHT_SUBSTANTIAL = 1.5
WEIGHT_LOW = 0.3
WEIGHT_NORMAL = 1.0


def classify_activity(activity: str) -> tuple[str, float]:
    """Return (category, weight) for a given activity string."""
    lower = activity.lower()
    for kw in SUBSTANTIAL_KEYWORDS:
        if kw in lower:
            return ("Substansial", WEIGHT_SUBSTANTIAL)
    for kw in LOW_VALUE_KEYWORDS:
        if kw in lower:
            return ("Non-Substansial", WEIGHT_LOW)
    return ("Normal", WEIGHT_NORMAL)


def enrich_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Add category, weight, and weighted-character columns."""
    classifications = df["Aktivitas"].apply(classify_activity)
    df = df.copy()
    df["Kategori"] = classifications.apply(lambda x: x[0])
    df["Bobot"] = classifications.apply(lambda x: x[1])
    df["Karakter Terbobot"] = df["Jumlah Karakter"] * df["Bobot"]
    return df


def compute_sks_factor(df: pd.DataFrame, deadline: datetime) -> pd.DataFrame:
    """For each member, compute the % of work done in the last 24 hours."""
    cutoff = deadline - timedelta(hours=24)
    summary_rows = []
    for name, grp in df.groupby("Nama Anggota"):
        total = grp["Jumlah Karakter"].sum()
        last24 = grp.loc[grp["Timestamp"] >= cutoff, "Jumlah Karakter"].sum()
        pct = (last24 / total * 100) if total > 0 else 0
        summary_rows.append({
            "Nama Anggota": name,
            "Total Karakter": total,
            "Karakter 24 Jam Terakhir": last24,
            "% Pekerjaan 24h Terakhir": round(pct, 1),
            "SKS Alert": pct >= 80,
        })
    return pd.DataFrame(summary_rows)


def gini_coefficient(values: np.ndarray) -> float:
    """Compute the Gini coefficient of an array of values."""
    values = values.astype(float)
    if values.sum() == 0:
        return 0.0
    sorted_vals = np.sort(values)
    n = len(sorted_vals)
    index = np.arange(1, n + 1)
    return float(((2 * index - n - 1) * sorted_vals).sum() / (n * sorted_vals.sum()))


def compute_fairness_score(df: pd.DataFrame) -> float:
    """Team fairness score 0-100 based on inverse Gini of weighted chars."""
    per_member = df.groupby("Nama Anggota")["Karakter Terbobot"].sum().values
    gini = gini_coefficient(per_member)
    return round((1 - gini) * 100, 1)


# ─────────────────────────────────────────────
# 3. MOCK AI AUDITOR
# ─────────────────────────────────────────────
def mock_ai_audit(df: pd.DataFrame, sks_df: pd.DataFrame) -> list[dict]:
    """Generate mock LLM-style insights for each member."""
    member_stats = (
        df.groupby("Nama Anggota")
        .agg(
            total_chars=("Jumlah Karakter", "sum"),
            weighted_chars=("Karakter Terbobot", "sum"),
            n_activities=("Aktivitas", "count"),
            n_days=("Timestamp", lambda s: s.dt.date.nunique()),
            pct_substantial=("Kategori", lambda s: round((s == "Substansial").mean() * 100, 1)),
        )
        .reset_index()
    )
    member_stats = member_stats.merge(sks_df[["Nama Anggota", "% Pekerjaan 24h Terakhir", "SKS Alert"]], on="Nama Anggota")

    # Determine rankings
    max_weighted = member_stats["weighted_chars"].max()
    mean_weighted = member_stats["weighted_chars"].mean()

    insights = []
    for _, row in member_stats.iterrows():
        name = row["Nama Anggota"]
        ratio = row["weighted_chars"] / max_weighted if max_weighted > 0 else 0

        # Determine status
        if row["SKS Alert"] and ratio > 0.4:
            status = "⚡ SKS Crammer"
            badge_class = "badge-yellow"
        elif ratio < 0.15:
            status = "🚨 Free-Rider Alert"
            badge_class = "badge-red"
        elif row["weighted_chars"] == max_weighted:
            status = "🏆 Paling Berkontribusi"
            badge_class = "badge-green"
        elif row["n_days"] >= 7 and not row["SKS Alert"]:
            status = "✅ Kontribusi Stabil"
            badge_class = "badge-blue"
        else:
            status = "✅ Kontribusi Stabil"
            badge_class = "badge-blue"

        # Generate narrative
        lines = []
        lines.append(f"**{name}** berkontribusi sebanyak **{row['total_chars']:,}** karakter "
                      f"({row['weighted_chars']:,.0f} terbobot) dalam **{row['n_activities']}** aktivitas "
                      f"selama **{row['n_days']}** hari kerja.")
        lines.append(f"Sebanyak **{row['pct_substantial']}%** aktivitasnya tergolong substansial.")

        if row["SKS Alert"]:
            lines.append(f"⚠️ **Peringatan SKS**: {row['% Pekerjaan 24h Terakhir']:.0f}% pekerjaan "
                          f"dilakukan dalam 24 jam terakhir sebelum deadline.")
        if ratio < 0.15:
            lines.append("📉 Kontribusi sangat rendah dibandingkan anggota lain. "
                          "Disarankan untuk meningkatkan partisipasi secara signifikan.")
        if row["weighted_chars"] == max_weighted:
            lines.append("🌟 Menjadi kontributor terbesar dalam tim dengan kontribusi berkualitas tinggi.")

        # Individual score
        quality_factor = min(row["pct_substantial"] / 100 * 1.2, 1.0)
        consistency_factor = min(row["n_days"] / 10, 1.0)
        sks_penalty = 0.5 if row["SKS Alert"] else 1.0
        volume_factor = min(ratio, 1.0)
        individual_score = round(
            (volume_factor * 0.4 + quality_factor * 0.3 + consistency_factor * 0.2 + sks_penalty * 0.1) * 100, 1
        )
        individual_score = min(individual_score, 100.0)

        insights.append({
            "name": name,
            "status": status,
            "badge_class": badge_class,
            "narrative": " ".join(lines),
            "individual_score": individual_score,
            "total_chars": row["total_chars"],
            "weighted_chars": row["weighted_chars"],
            "n_activities": row["n_activities"],
            "n_days": row["n_days"],
            "pct_substantial": row["pct_substantial"],
            "sks_pct": row["% Pekerjaan 24h Terakhir"],
            "sks_alert": row["SKS Alert"],
        })

    # Sort by weighted_chars descending
    insights.sort(key=lambda x: x["weighted_chars"], reverse=True)
    return insights


# ─────────────────────────────────────────────
# 4. VISUALIZATION HELPERS
# ─────────────────────────────────────────────
PLOTLY_TEMPLATE = "plotly_dark"
COLOR_PALETTE = ["#667eea", "#764ba2", "#f093fb", "#4fd1c5", "#f6ad55", "#fc8181"]


def create_pie_chart(df: pd.DataFrame) -> go.Figure:
    """Pie chart of weighted character contribution share."""
    share = df.groupby("Nama Anggota")["Karakter Terbobot"].sum().reset_index()
    share.columns = ["Nama Anggota", "Karakter Terbobot"]
    fig = px.pie(
        share, names="Nama Anggota", values="Karakter Terbobot",
        color_discrete_sequence=COLOR_PALETTE,
        hole=0.45,
    )
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#e0e0e0"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        margin=dict(t=30, b=30, l=20, r=20),
        height=380,
    )
    fig.update_traces(
        textinfo="percent+label",
        textfont_size=13,
        marker=dict(line=dict(color="#1a1a2e", width=2)),
    )
    return fig


def create_bar_chart(df: pd.DataFrame) -> go.Figure:
    """Stacked bar chart — characters by category per member."""
    grouped = (
        df.groupby(["Nama Anggota", "Kategori"])["Jumlah Karakter"]
        .sum()
        .reset_index()
    )
    category_colors = {
        "Substansial": "#667eea",
        "Normal": "#a78bfa",
        "Non-Substansial": "#fc8181",
    }
    fig = px.bar(
        grouped, x="Nama Anggota", y="Jumlah Karakter", color="Kategori",
        barmode="stack",
        color_discrete_map=category_colors,
        text_auto=True,
    )
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#e0e0e0"),
        xaxis_title="",
        yaxis_title="Jumlah Karakter",
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
        margin=dict(t=30, b=30, l=20, r=20),
        height=400,
    )
    fig.update_traces(textfont_size=11, textposition="inside")
    return fig


def create_timeline_chart(df: pd.DataFrame) -> go.Figure:
    """Cumulative character timeline per member."""
    df_sorted = df.sort_values("Timestamp")
    df_sorted["Tanggal"] = df_sorted["Timestamp"].dt.date
    daily = (
        df_sorted.groupby(["Nama Anggota", "Tanggal"])["Jumlah Karakter"]
        .sum()
        .reset_index()
    )
    # Make cumulative per member
    daily = daily.sort_values(["Nama Anggota", "Tanggal"])
    daily["Kumulatif"] = daily.groupby("Nama Anggota")["Jumlah Karakter"].cumsum()

    fig = px.line(
        daily, x="Tanggal", y="Kumulatif", color="Nama Anggota",
        markers=True,
        color_discrete_sequence=COLOR_PALETTE,
    )
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#e0e0e0"),
        xaxis_title="Tanggal",
        yaxis_title="Karakter Kumulatif",
        legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
        margin=dict(t=30, b=30, l=20, r=20),
        height=400,
    )
    fig.update_traces(line=dict(width=3), marker=dict(size=7))
    return fig


# ─────────────────────────────────────────────
# 5. MAIN APPLICATION
# ─────────────────────────────────────────────
def main():
    # ── Hero header ──
    st.markdown(
        '<div class="hero">'
        '<h1>🔍 CollabCheck AI</h1>'
        '<p>Collaborative Fairness Auditor — Deteksi kontribusi tim secara adil & transparan</p>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # ── Sidebar ──
    with st.sidebar:
        st.markdown("## ⚙️ Pengaturan")
        st.markdown("---")

        st.markdown("### 📂 Data Source")
        uploaded_file = st.file_uploader(
            "Upload CSV (opsional)", type=["csv"],
            help="Kolom wajib: Nama Anggota, Timestamp, Aktivitas, Jumlah Karakter",
        )

        st.markdown("---")
        st.markdown("### 📅 Deadline Proyek")
        deadline_date = st.date_input("Tanggal deadline", value=datetime(2026, 6, 12).date())
        deadline_time = st.time_input("Waktu deadline", value=datetime(2026, 6, 12, 23, 59).time())
        deadline = datetime.combine(deadline_date, deadline_time)

    # ── Load data ──
    if uploaded_file is not None:
        try:
            raw = pd.read_csv(uploaded_file)
            required_cols = {"Nama Anggota", "Timestamp", "Aktivitas", "Jumlah Karakter"}
            if not required_cols.issubset(set(raw.columns)):
                st.error(f"CSV harus memiliki kolom: {', '.join(required_cols)}")
                st.stop()
            raw["Timestamp"] = pd.to_datetime(raw["Timestamp"])
            st.sidebar.success("✅ Data berhasil dimuat!")
        except Exception as e:
            st.error(f"Gagal membaca CSV: {e}")
            st.stop()
    else:
        raw = generate_dummy_data()
        st.sidebar.info("ℹ️ Menggunakan dataset demo")

    # Enrich
    df = enrich_dataframe(raw)

    # ── Sidebar filter ──
    with st.sidebar:
        st.markdown("---")
        st.markdown("### 👥 Filter Anggota")
        all_members = sorted(df["Nama Anggota"].unique())
        selected_members = st.multiselect(
            "Pilih anggota untuk ditampilkan",
            options=all_members,
            default=all_members,
        )

    if not selected_members:
        st.warning("Silakan pilih minimal satu anggota di sidebar.")
        st.stop()

    df_filtered = df[df["Nama Anggota"].isin(selected_members)].copy()

    # ── Compute metrics ──
    fairness_score = compute_fairness_score(df_filtered)
    sks_df = compute_sks_factor(df_filtered, deadline)
    insights = mock_ai_audit(df_filtered, sks_df)

    # ── Top metrics row ──
    st.markdown('<div class="section-title">📊 Ringkasan Tim</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Metrik utama performa kolaborasi</div>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    # Fairness Score colour
    if fairness_score >= 70:
        score_emoji = "🟢"
    elif fairness_score >= 45:
        score_emoji = "🟡"
    else:
        score_emoji = "🔴"

    with col1:
        st.markdown(
            f'<div class="card metric-big">'
            f'<div class="value">{fairness_score}</div>'
            f'<div class="label">{score_emoji} Fairness Score</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with col2:
        total_chars = df_filtered["Jumlah Karakter"].sum()
        st.markdown(
            f'<div class="card metric-big">'
            f'<div class="value">{total_chars:,}</div>'
            f'<div class="label">Total Karakter</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f'<div class="card metric-big">'
            f'<div class="value">{len(selected_members)}</div>'
            f'<div class="label">Anggota Tim</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    with col4:
        sks_count = sks_df["SKS Alert"].sum()
        st.markdown(
            f'<div class="card metric-big">'
            f'<div class="value">{sks_count}</div>'
            f'<div class="label">⚡ SKS Alert</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # ── Charts ──
    st.markdown('<div class="section-title">📈 Visualisasi Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Analisis visual kontribusi dan aktivitas tim</div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["🥧 Kontribusi", "📊 Kategori Aktivitas", "📅 Timeline"])

    with tab1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("#### Persentase Kontribusi Terbobot")
        st.plotly_chart(create_pie_chart(df_filtered), use_container_width=True, key="pie")
        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("#### Karakter per Kategori Aktivitas")
        st.plotly_chart(create_bar_chart(df_filtered), use_container_width=True, key="bar")
        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("#### Tren Pengerjaan Kumulatif")
        st.plotly_chart(create_timeline_chart(df_filtered), use_container_width=True, key="timeline")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # ── SKS Factor Table ──
    st.markdown('<div class="section-title">⏰ SKS Factor Analysis</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Deteksi pola pengerjaan mendadak (>80% pekerjaan dalam 24 jam terakhir)</div>',
        unsafe_allow_html=True,
    )

    sks_display = sks_df[sks_df["Nama Anggota"].isin(selected_members)].copy()

    st.markdown('<div class="card">', unsafe_allow_html=True)
    for _, row in sks_display.iterrows():
        alert_icon = "🔴" if row["SKS Alert"] else "🟢"
        pct_bar_width = min(row["% Pekerjaan 24h Terakhir"], 100)
        bar_color = "#ef4444" if row["SKS Alert"] else "#10b981"
        st.markdown(
            f"""
            <div style="display:flex; align-items:center; gap:16px; margin-bottom:12px;">
                <span style="font-size:1.3rem;">{alert_icon}</span>
                <div style="flex:1;">
                    <div style="font-weight:600;">{row['Nama Anggota']}</div>
                    <div style="background:rgba(255,255,255,0.06); border-radius:6px; height:10px; margin-top:4px; overflow:hidden;">
                        <div style="width:{pct_bar_width}%; height:100%; background:{bar_color}; border-radius:6px; transition: width 0.5s ease;"></div>
                    </div>
                </div>
                <span style="font-weight:700; color:{bar_color}; min-width:55px; text-align:right;">
                    {row['% Pekerjaan 24h Terakhir']:.0f}%
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # ── AI Auditor Insights ──
    st.markdown('<div class="section-title">🤖 AI Auditor Insights</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Analisis otomatis performa setiap anggota (Mock AI Analysis)</div>',
        unsafe_allow_html=True,
    )

    filtered_insights = [i for i in insights if i["name"] in selected_members]

    for insight in filtered_insights:
        st.markdown(
            f"""
            <div class="insight-card">
                <h4>{insight['name']}
                    <span class="badge {insight['badge_class']}" style="margin-left:10px; vertical-align:middle;">
                        {insight['status']}
                    </span>
                </h4>
                <div style="display:flex; gap:24px; flex-wrap:wrap; margin-bottom:10px;">
                    <div>
                        <span style="color:#888; font-size:0.78rem;">SKOR INDIVIDU</span><br/>
                        <span style="font-size:1.3rem; font-weight:800; color:{'#10b981' if insight['individual_score'] >= 60 else '#f59e0b' if insight['individual_score'] >= 35 else '#ef4444'};">
                            {insight['individual_score']}
                        </span>
                    </div>
                    <div>
                        <span style="color:#888; font-size:0.78rem;">KARAKTER</span><br/>
                        <span style="font-size:1.1rem; font-weight:600;">{insight['total_chars']:,}</span>
                    </div>
                    <div>
                        <span style="color:#888; font-size:0.78rem;">TERBOBOT</span><br/>
                        <span style="font-size:1.1rem; font-weight:600;">{insight['weighted_chars']:,.0f}</span>
                    </div>
                    <div>
                        <span style="color:#888; font-size:0.78rem;">AKTIVITAS</span><br/>
                        <span style="font-size:1.1rem; font-weight:600;">{insight['n_activities']}</span>
                    </div>
                    <div>
                        <span style="color:#888; font-size:0.78rem;">HARI AKTIF</span><br/>
                        <span style="font-size:1.1rem; font-weight:600;">{insight['n_days']}</span>
                    </div>
                    <div>
                        <span style="color:#888; font-size:0.78rem;">% SUBSTANSIAL</span><br/>
                        <span style="font-size:1.1rem; font-weight:600;">{insight['pct_substantial']}%</span>
                    </div>
                </div>
                <p>{insight['narrative']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # ── Raw data expander ──
    with st.expander("📋 Lihat Data Mentah", expanded=False):
        st.dataframe(
            df_filtered[["Nama Anggota", "Timestamp", "Aktivitas", "Jumlah Karakter", "Kategori", "Bobot", "Karakter Terbobot"]]
            .sort_values("Timestamp", ascending=False)
            .reset_index(drop=True),
            use_container_width=True,
            height=400,
        )

    # ── Footer ──
    st.markdown(
        """
        <div style="text-align:center; padding:30px 0 10px 0;">
            <span style="color:#555; font-size:0.8rem;">
                CollabCheck AI v1.0 — Collaborative Fairness Auditor &nbsp;|&nbsp;
                Built with Streamlit + Plotly + Pandas
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
