import sqlite3
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "sport_performance.db"

st.set_page_config(
    page_title="Sport Performance Analyzer",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Database ----------
def connect():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS tests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                athlete TEXT NOT NULL,
                age INTEGER,
                gender TEXT,
                test_date TEXT NOT NULL,
                pushups INTEGER,
                situps INTEGER,
                squats INTEGER,
                plank_seconds INTEGER,
                run_minutes REAL,
                notes TEXT
            )
        """)
        con.commit()

def load_data():
    with connect() as con:
        return pd.read_sql_query("SELECT * FROM tests ORDER BY test_date DESC, id DESC", con)

def save_test(values):
    with connect() as con:
        con.execute("""
            INSERT INTO tests
            (athlete, age, gender, test_date, pushups, situps, squats, plank_seconds, run_minutes, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, values)
        con.commit()

def delete_test(test_id):
    with connect() as con:
        con.execute("DELETE FROM tests WHERE id = ?", (int(test_id),))
        con.commit()

init_db()

# ---------- Scoring ----------
def score_test(row):
    # Simple illustrative scoring rubric for a classroom project.
    # These thresholds are NOT clinical standards and should be adjusted
    # for age, sex, sport, and a validated fitness-testing protocol.
    components = []
    if pd.notna(row.get("pushups")):
        components.append(min(float(row["pushups"]) / 40 * 100, 100))
    if pd.notna(row.get("situps")):
        components.append(min(float(row["situps"]) / 40 * 100, 100))
    if pd.notna(row.get("squats")):
        components.append(min(float(row["squats"]) / 50 * 100, 100))
    if pd.notna(row.get("plank_seconds")):
        components.append(min(float(row["plank_seconds"]) / 120 * 100, 100))
    if pd.notna(row.get("run_minutes")) and float(row["run_minutes"]) > 0:
        # For a fixed-distance run, a lower time is better. Example target: 8 min.
        components.append(min(8 / float(row["run_minutes"]) * 100, 100))
    return round(sum(components) / len(components), 1) if components else None

def category(score):
    if score is None:
        return "Belum ada data"
    if score >= 85:
        return "Sangat baik"
    if score >= 70:
        return "Baik"
    if score >= 55:
        return "Cukup"
    return "Perlu ditingkatkan"

def with_scores(df):
    if df.empty:
        return df
    df = df.copy()
    df["score"] = df.apply(score_test, axis=1)
    df["category"] = df["score"].apply(category)
    return df

# ---------- Styling ----------
st.markdown("""
<style>
    .block-container {padding-top: 1.6rem; padding-bottom: 2.5rem;}
    [data-testid="stMetric"] {
        background: #f3f6fb; border: 1px solid #e2e8f0;
        padding: 14px 16px; border-radius: 12px;
    }
    .hero {
        padding: 24px 26px; border-radius: 16px;
        background: linear-gradient(110deg, #102a43, #176b87);
        color: white; margin-bottom: 18px;
    }
    .hero h1 {color: white; margin: 0; font-size: 2rem;}
    .hero p {color: #e5f3f8; margin: 6px 0 0 0;}
    .small-note {color: #64748b; font-size: .88rem;}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🏋️ SPORT PERFORMANCE")
st.sidebar.caption("FITNESS & KEBUGARAN")
page = st.sidebar.radio(
    "MENU APLIKASI",
    ["Dashboard", "Input Hasil Tes", "Data & Riwayat", "Analisis Atlet", "Panduan"],
)
st.sidebar.divider()
st.sidebar.caption("Kelompok 8 • Proyek Teknologi Olahraga")

df_raw = load_data()
df = with_scores(df_raw)

# ---------- Dashboard ----------
if page == "Dashboard":
    st.markdown("""
    <div class="hero">
      <h1>SPORT PERFORMANCE ANALYZER</h1>
      <p>Sistem pencatatan, pemantauan, dan evaluasi performa fitness & kebugaran.</p>
    </div>
    """, unsafe_allow_html=True)

    athletes = df["athlete"].nunique() if not df.empty else 0
    tests = len(df)
    avg_score = df["score"].mean() if tests else 0
    best_score = df["score"].max() if tests else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Peserta terdaftar", athletes)
    c2.metric("Total tes", tests)
    c3.metric("Rata-rata skor", f"{avg_score:.1f}/100" if tests else "—")
    c4.metric("Skor tertinggi", f"{best_score:.1f}/100" if tests else "—")

    st.subheader("Ringkasan data")
    if df.empty:
        st.info("Belum ada data tes. Buka menu **Input Hasil Tes** untuk memasukkan hasil peserta pertama.")
    else:
        left, right = st.columns(2)
        with left:
            counts = df["category"].value_counts().rename_axis("Kategori").reset_index(name="Jumlah")
            fig = px.pie(counts, names="Kategori", values="Jumlah", hole=0.48,
                         title="Distribusi kategori hasil tes")
            st.plotly_chart(fig, use_container_width=True)
        with right:
            trend = df.groupby("test_date", as_index=False)["score"].mean().sort_values("test_date")
            fig = px.line(trend, x="test_date", y="score", markers=True,
                          title="Rata-rata skor berdasarkan tanggal")
            fig.update_yaxes(range=[0, 100], title="Skor (0–100)")
            fig.update_xaxes(title="Tanggal")
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Tes terbaru")
        show = df[["test_date", "athlete", "score", "category"]].head(8).copy()
        show.columns = ["Tanggal", "Peserta", "Skor", "Kategori"]
        st.dataframe(show, use_container_width=True, hide_index=True)

# ---------- Input ----------
elif page == "Input Hasil Tes":
    st.title("📝 Input Hasil Tes Kebugaran")
    st.write("Masukkan data peserta dan hasil tes. Kolom tes boleh diisi sesuai tes yang dilakukan.")
    with st.form("test_form", clear_on_submit=True):
        a, b, c = st.columns(3)
        with a:
            athlete = st.text_input("Nama peserta *", placeholder="Contoh: Andi")
            age = st.number_input("Usia", min_value=10, max_value=90, value=20)
        with b:
            gender = st.selectbox("Jenis kelamin", ["Tidak diisi", "Laki-laki", "Perempuan"])
            test_date = st.date_input("Tanggal tes", value=date.today())
        with c:
            st.markdown("**Petunjuk:** gunakan protokol dan durasi tes yang sama saat membandingkan hasil.")

        st.divider()
        st.subheader("Hasil tes")
        x1, x2, x3 = st.columns(3)
        with x1:
            pushups = st.number_input("Push-up (repetisi)", min_value=0, max_value=500, value=0)
            situps = st.number_input("Sit-up (repetisi)", min_value=0, max_value=500, value=0)
        with x2:
            squats = st.number_input("Squat (repetisi)", min_value=0, max_value=500, value=0)
            plank = st.number_input("Plank (detik)", min_value=0, max_value=3600, value=0)
        with x3:
            run_minutes = st.number_input("Waktu lari jarak tetap (menit)", min_value=0.0, max_value=300.0, value=0.0, step=0.1,
                                           help="Masukkan waktu untuk jarak yang sama setiap tes. Contoh: 8.5 menit untuk 1,6 km.")
            notes = st.text_area("Catatan (opsional)", placeholder="Contoh: kondisi lapangan, kendala, atau catatan pelatih.")

        submitted = st.form_submit_button("💾 Simpan hasil tes", type="primary", use_container_width=True)
        if submitted:
            if not athlete.strip():
                st.error("Nama peserta wajib diisi.")
            elif not any([pushups, situps, squats, plank, run_minutes]):
                st.error("Isi minimal satu hasil tes selain nol.")
            else:
                save_test((
                    athlete.strip(), int(age), gender, test_date.isoformat(),
                    int(pushups) if pushups else None,
                    int(situps) if situps else None,
                    int(squats) if squats else None,
                    int(plank) if plank else None,
                    float(run_minutes) if run_minutes else None,
                    notes.strip()
                ))
                st.success("Hasil tes berhasil disimpan.")
                st.rerun()

    st.warning("Skor adalah indeks simulasi untuk proyek pembelajaran, bukan standar medis atau diagnosis kebugaran. Tes lari membandingkan waktu pada jarak yang sama.")

# ---------- History ----------
elif page == "Data & Riwayat":
    st.title("📚 Data & Riwayat Tes")
    if df.empty:
        st.info("Belum ada data yang tersimpan.")
    else:
        names = ["Semua peserta"] + sorted(df["athlete"].dropna().unique().tolist())
        selected = st.selectbox("Filter peserta", names)
        filtered = df if selected == "Semua peserta" else df[df["athlete"] == selected]
        display_cols = ["id", "test_date", "athlete", "age", "gender", "pushups", "situps", "squats", "plank_seconds", "run_minutes", "score", "category", "notes"]
        labels = {
            "id":"ID", "test_date":"Tanggal", "athlete":"Peserta", "age":"Usia",
            "gender":"Jenis kelamin", "pushups":"Push-up", "situps":"Sit-up",
            "squats":"Squat", "plank_seconds":"Plank (detik)", "run_minutes":"Lari (menit)",
            "score":"Skor", "category":"Kategori", "notes":"Catatan"
        }
        table = filtered[display_cols].rename(columns=labels)
        st.dataframe(table, use_container_width=True, hide_index=True)
        csv = filtered.to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇️ Unduh data CSV", data=csv, file_name="data_tes_kebugaran.csv", mime="text/csv")

        st.subheader("Hapus data tes")
        options = {f'ID {r.id} — {r.athlete} — {r.test_date}': int(r.id) for r in filtered.itertuples()}
        choice = st.selectbox("Pilih data yang ingin dihapus", list(options.keys()))
        if st.button("Hapus data terpilih", type="secondary"):
            delete_test(options[choice])
            st.success("Data dihapus.")
            st.rerun()

# ---------- Athlete analysis ----------
elif page == "Analisis Atlet":
    st.title("📈 Analisis Perkembangan Atlet")
    if df.empty:
        st.info("Tambahkan data terlebih dahulu melalui menu Input Hasil Tes.")
    else:
        names = sorted(df["athlete"].dropna().unique().tolist())
        selected = st.selectbox("Pilih peserta", names)
        person = df[df["athlete"] == selected].sort_values(["test_date", "id"])
        latest = person.iloc[-1]
        previous = person.iloc[-2] if len(person) > 1 else None

        c1, c2, c3 = st.columns(3)
        c1.metric("Skor terbaru", f"{latest['score']:.1f}/100")
        c2.metric("Kategori", latest["category"])
        if previous is not None:
            delta = round(float(latest["score"]) - float(previous["score"]), 1)
            c3.metric("Perubahan dari tes sebelumnya", f"{delta:+.1f} poin")
        else:
            c3.metric("Jumlah tes", "1")

        trend = person[["test_date", "score"]].copy()
        trend["Urutan tes"] = range(1, len(trend) + 1)
        fig = px.line(trend, x="test_date", y="score", markers=True,
                      title=f"Perkembangan skor — {selected}")
        fig.update_yaxes(range=[0, 100], title="Skor (0–100)")
        fig.update_xaxes(title="Tanggal tes")
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Hasil tes terakhir")
        metrics = {
            "Push-up": latest["pushups"],
            "Sit-up": latest["situps"],
            "Squat": latest["squats"],
            "Plank (detik)": latest["plank_seconds"],
            "Lari (menit)": latest["run_minutes"],
        }
        st.write(" | ".join([f"**{k}:** {v if pd.notna(v) else 'Belum diisi'}" for k, v in metrics.items()]))

        st.subheader("Saran latihan umum")
        score = float(latest["score"])
        if score >= 85:
            st.success("Pertahankan konsistensi. Tingkatkan latihan secara bertahap dan tetap sisipkan waktu pemulihan.")
        elif score >= 70:
            st.info("Pertahankan rutinitas dan fokus pada komponen tes dengan hasil paling rendah.")
        elif score >= 55:
            st.warning("Tingkatkan latihan dasar secara bertahap. Perhatikan teknik gerakan, istirahat, dan pemulihan.")
        else:
            st.warning("Mulai dari intensitas ringan dan tingkatkan secara perlahan. Hentikan latihan jika terasa nyeri atau tidak nyaman.")
        st.caption("Saran ini bersifat umum, bukan program medis atau pengganti penilaian pelatih/tenaga kesehatan.")

# ---------- Guide ----------
else:
    st.title("ℹ️ Panduan Penggunaan")
    st.markdown("""
    ### Alur penggunaan
    1. Buka **Input Hasil Tes**.
    2. Masukkan nama peserta, usia, tanggal, dan hasil tes yang dilakukan.
    3. Tekan **Simpan hasil tes**.
    4. Buka **Dashboard** untuk melihat ringkasan.
    5. Buka **Analisis Atlet** untuk melihat perkembangan peserta.
    6. Buka **Data & Riwayat** untuk memfilter, mengunduh, atau menghapus data.

    ### Penjelasan tes
    - **Push-up:** jumlah repetisi sesuai protokol yang ditentukan.
    - **Sit-up:** jumlah repetisi sesuai protokol yang ditentukan.
    - **Squat:** jumlah repetisi dengan teknik yang konsisten.
    - **Plank:** lama menahan posisi dalam detik.
    - **Lari:** waktu tempuh untuk jarak yang sama pada setiap pengukuran.

    ### Catatan penting tentang skor
    Skor 0–100 pada versi awal ini merupakan indeks sederhana untuk demonstrasi proyek.
    Ambang batasnya belum divalidasi sebagai norma kebugaran berdasarkan usia dan jenis kelamin.
    Untuk penelitian atau penilaian resmi, kelompok perlu menetapkan protokol tes dan norma
    yang sesuai, lalu menguji validitas serta reliabilitasnya.

    ### Penyimpanan
    Data disimpan secara lokal di file `sport_performance.db` pada folder aplikasi.
    Simpan salinan file tersebut untuk melakukan pencadangan.
    """)
