import glob  # Mencari file jadwal di folder proyek
import html  # Mengamankan teks nama klub/ronde saat render HTML kartu
import json  # Mengolah request & respons JSON ke Groq API
import os  # Mengecek keberadaan berkas jadwal di folder proyek
import re  # Memecah kata/ronde/tanggal/klub saat pencocokan konteks
import urllib.error  # Menangani error HTTP/jaringan saat memanggil API
import urllib.request  # Mengirim request HTTP ke endpoint Groq API
import pandas as pd  # Membaca dan mengolah data jadwal
import streamlit as st  # Membangun antarmuka aplikasi web

GROQ_API_KEY_DEFAULT = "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"
MODEL_PRIORITAS = [
    "llama-3.1-8b-instant",
    "llama-3.3-70b-versatile",
    "gemma2-9b-it",
    "qwen/qwen3-32b",
    "openai/gpt-oss-20b",
]

st.set_page_config(
    page_title="EPL 2026/27 • Jadwal & Asisten Premier League",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.stApp {
    background-color: #f3f7f5;
}

section[data-testid="stSidebar"] {
    background-color: #09261c;
    border-right: 1px solid #164232;
}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #ecfdf5 !important;
}

.top-header {
    background: linear-gradient(120deg, #063b2b 0%, #0b6e4f 55%, #109e6e 100%);
    border-radius: 16px;
    padding: 1.25rem 1.6rem;
    color: #ffffff;
    margin-bottom: 1rem;
    box-shadow: 0 10px 24px rgba(6, 59, 43, 0.14);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}

.main-title {
    font-size: 1.55rem;
    font-weight: 800;
    margin: 0;
    color: #ffffff;
}

.sub-title {
    margin: 0.25rem 0 0 0;
    font-size: 0.86rem;
    color: #d1fae5;
}

.season-badge {
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 999px;
    padding: 0.4rem 0.9rem;
    font-size: 0.8rem;
    font-weight: 700;
    color: #ffffff;
}

.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.8rem;
    margin-bottom: 1rem;
}

@media (max-width: 900px) {
    .kpi-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

.kpi-box {
    background: #ffffff;
    border: 1px solid #e1ece6;
    border-radius: 13px;
    padding: 0.85rem 1.05rem;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.03);
}

.kpi-title {
    font-size: 0.72rem;
    font-weight: 700;
    color: #52665c;
    text-transform: uppercase;
    letter-spacing: 0.03em;
}

.kpi-num {
    font-size: 1.28rem;
    font-weight: 800;
    color: #063b2b;
    margin: 0.18rem 0 0.08rem 0;
}

.kpi-desc {
    font-size: 0.77rem;
    color: #0d825b;
    font-weight: 600;
}

.chat-shell {
    background: #ffffff;
    border: 1px solid #dce7e2;
    border-radius: 16px;
    padding: 1.15rem 1.3rem;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    margin-bottom: 0.85rem;
}

.catalog-count {
    font-size: 1.1rem;
    font-weight: 800;
    color: #0d825b;
    margin: 0.2rem 0 0.9rem 0;
}

.match-card {
    background: #ffffff;
    border: 1px solid #d5e5dd;
    border-left: 5px solid #109e6e;
    border-radius: 14px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.95rem;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
}

.match-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.6rem;
    margin-bottom: 0.75rem;
}

.match-round {
    font-size: 0.8rem;
    font-weight: 800;
    color: #064e3b;
}

.match-meta {
    font-size: 0.8rem;
    color: #52665c;
    font-weight: 600;
}

.teams-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.6rem;
    margin: 0.45rem 0 0.85rem 0;
}

.team-block {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    min-width: 0;
    flex: 1;
}

.team-block.away {
    justify-content: flex-end;
    text-align: right;
}

.team-logo {
    width: 34px;
    height: 34px;
    object-fit: contain;
    flex-shrink: 0;
    border-radius: 8px;
    background: #f8fafc;
    padding: 2px;
    border: 1px solid #e2e8f0;
}

.team-name {
    font-size: 0.96rem;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.2;
}

.vs-box {
    background: #eef6f2;
    color: #065f46;
    font-weight: 800;
    font-size: 0.8rem;
    padding: 0.25rem 0.65rem;
    border-radius: 999px;
    flex-shrink: 0;
}

.match-bottom {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    padding-top: 0.55rem;
    border-top: 1px dashed #e2e8f0;
}

.score-text {
    font-size: 0.92rem;
    font-weight: 800;
    color: #0d825b;
}

.status-chip {
    background: #eef6f2;
    color: #065f46;
    border: 1px solid #c7e2d5;
    border-radius: 8px;
    padding: 0.2rem 0.6rem;
    font-size: 0.76rem;
    font-weight: 700;
}

.status-chip.done {
    background: #eef2ff;
    color: #1e3a8a;
    border-color: #c7d2fe;
}
</style>
""",
    unsafe_allow_html=True,
)

LOGO_KLUB = {
    "arsenal fc": "https://resources.premierleague.com/premierleague/badges/50/t3.png",
    "aston villa fc": "https://resources.premierleague.com/premierleague/badges/50/t7.png",
    "afc bournemouth": "https://resources.premierleague.com/premierleague/badges/50/t91.png",
    "brentford fc": "https://resources.premierleague.com/premierleague/badges/50/t94.png",
    "brighton & hove albion fc": "https://resources.premierleague.com/premierleague/badges/50/t36.png",
    "chelsea fc": "https://resources.premierleague.com/premierleague/badges/50/t8.png",
    "coventry city fc": "https://resources.premierleague.com/premierleague/badges/50/t9.png",
    "crystal palace fc": "https://resources.premierleague.com/premierleague/badges/50/t31.png",
    "everton fc": "https://resources.premierleague.com/premierleague/badges/50/t11.png",
    "fulham fc": "https://resources.premierleague.com/premierleague/badges/50/t54.png",
    "hull city afc": "https://resources.premierleague.com/premierleague/badges/50/t88.png",
    "ipswich town fc": "https://resources.premierleague.com/premierleague/badges/50/t40.png",
    "leeds united fc": "https://resources.premierleague.com/premierleague/badges/50/t2.png",
    "liverpool fc": "https://resources.premierleague.com/premierleague/badges/50/t14.png",
    "manchester city fc": "https://resources.premierleague.com/premierleague/badges/50/t43.png",
    "manchester united fc": "https://resources.premierleague.com/premierleague/badges/50/t1.png",
    "newcastle united fc": "https://resources.premierleague.com/premierleague/badges/50/t4.png",
    "nottingham forest fc": "https://resources.premierleague.com/premierleague/badges/50/t17.png",
    "sunderland afc": "https://resources.premierleague.com/premierleague/badges/50/t56.png",
    "tottenham hotspur fc": "https://resources.premierleague.com/premierleague/badges/50/t6.png",
}

FAQ_JADWAL_EPL = [
    {
        "topik": "1. Cakupan Jadwal Musim 2026/27",
        "kata_kunci": ["jadwal", "musim", "2026", "2027", "premier league", "laga"],
        "isi": "Menyajikan seluruh jadwal pertandingan Premier League musim 2026/27 beserta ronde, tanggal, jam kickoff, tim tuan rumah, tim tamu, status, dan skor.",
    },
    {
        "topik": "2. Informasi Setiap Pertandingan",
        "kata_kunci": ["ronde", "matchday", "tanggal", "jam", "kickoff", "informasi"],
        "isi": "Setiap pertandingan memuat matchday/ronde, tanggal main, jam kickoff, klub tuan rumah (Home), klub tamu (Away), status laga, dan skor.",
    },
    {
        "topik": "3. Status Scheduled (Belum Main)",
        "kata_kunci": ["scheduled", "skor", "belum main", "terjadwal", "mendatang"],
        "isi": "Laga berstatus Scheduled adalah pertandingan yang belum dimainkan sehingga belum memiliki skor akhir.",
    },
    {
        "topik": "4. Status Finished (Sudah Selesai)",
        "kata_kunci": ["finished", "ft", "ht", "skor", "hasil", "selesai"],
        "isi": "Laga berstatus Finished sudah selesai dimainkan dan menampilkan skor akhir serta skor babak pertama (HT) jika tersedia.",
    },
    {
        "topik": "5. Skor Babak Pertama (HT) & Skor Akhir",
        "kata_kunci": ["ht", "ft", "babak pertama", "skor", "hasil"],
        "isi": "Untuk pertandingan yang sudah rampung, catatan skor menampilkan hasil penuh dan skor babak pertama (HT) apabila tercatat.",
    },
    {
        "topik": "6. Pencarian & Filter Nama Klub",
        "kata_kunci": ["filter", "cari", "klub", "arsenal", "liverpool", "pencarian"],
        "isi": "Gunakan kolom Filter nama klub di sidebar pada menu Jadwal Pertandingan untuk menyaring pertandingan berdasarkan nama klub.",
    },
    {
        "topik": "7. Posisi Tuan Rumah & Tim Tamu",
        "kata_kunci": ["home", "away", "tuan rumah", "tamu", "vs", "lawan"],
        "isi": "Pada kartu pertandingan, tim di sebelah kiri adalah tuan rumah dan tim di sebelah kanan adalah tim tamu.",
    },
    {
        "topik": "8. Asisten Tanya Jawab Jadwal",
        "kata_kunci": ["asisten", "tanya", "jawab", "chat", "pertanyaan"],
        "isi": "Asisten membantu menjawab pertanyaan seputar jadwal pertandingan, ronde, jam main, klub, dan status laga berdasarkan data musim 2026/27.",
    },
    {
        "topik": "9. Akurasi & Ketersediaan Data",
        "kata_kunci": ["akurasi", "batas", "tidak tersedia", "fakta", "validasi"],
        "isi": "Jawaban disesuaikan dengan data jadwal yang tersedia dan tidak mengarang skor untuk laga yang belum dimainkan.",
    },
]


def _logo_url(nama_klub):
    """Mengambil URL logo klub dari kamus atau fallback avatar inisial."""
    kunci = str(nama_klub).strip().lower()
    if kunci in LOGO_KLUB:
        return LOGO_KLUB[kunci]
    inisial = "".join(w[0] for w in str(nama_klub).split() if w and w[0].isalnum())[:2].upper() or "FC"
    return f"https://ui-avatars.com/api/?name={inisial}&background=065f46&color=ffffff&bold=true&size=64"


def _cari_kolom(df_cols, kandidat):
    """Mencari nama kolom yang cocok secara case-insensitive."""
    peta_low = {c.lower().strip(): c for c in df_cols}
    for k in kandidat:
        if k.lower() in peta_low:
            return peta_low[k.lower()]
    return None


def _normalkan_csv_jadwal(df_raw):
    """Menyeragamkan kolom data jadwal agar konsisten di kartu dan asisten."""
    if df_raw is None or df_raw.empty:
        return pd.DataFrame()

    cols = list(df_raw.columns)
    c_home = _cari_kolom(cols, ["team1", "home", "home_team", "tuan_rumah"])
    c_away = _cari_kolom(cols, ["team2", "away", "away_team", "tamu"])
    if not c_home or not c_away:
        return pd.DataFrame()

    c_round = _cari_kolom(cols, ["round", "matchday", "week", "pekan"])
    c_date = _cari_kolom(cols, ["date", "tanggal", "tgl"])
    c_time = _cari_kolom(cols, ["time", "jam", "kickoff"])
    c_score = _cari_kolom(cols, ["score", "ft", "result", "skor"])
    c_status = _cari_kolom(cols, ["status", "state"])
    c_ht_h = _cari_kolom(cols, ["ht_home"])
    c_ht_a = _cari_kolom(cols, ["ht_away"])

    df_out = pd.DataFrame()
    df_out["Round"] = df_raw[c_round].fillna("-").astype(str) if c_round else "Premier League"
    df_out["Date"] = df_raw[c_date].fillna("-").astype(str) if c_date else "-"
    df_out["Time"] = df_raw[c_time].fillna("-").astype(str) if c_time else "-"
    df_out["Home"] = df_raw[c_home].fillna("-").astype(str)
    df_out["Away"] = df_raw[c_away].fillna("-").astype(str)

    skor_list = []
    status_list = []
    for i in range(len(df_raw)):
        raw_status = ""
        if c_status and pd.notna(df_raw.iloc[i][c_status]):
            raw_status = str(df_raw.iloc[i][c_status]).strip()

        raw_score = ""
        if c_score and pd.notna(df_raw.iloc[i][c_score]):
            raw_score = str(df_raw.iloc[i][c_score]).strip()

        ada_skor = raw_score and raw_score.lower() not in {"nan", "none", "-", "belum ada skor", "terjadwal"}
        if ada_skor:
            teks_skor = raw_score
            if c_ht_h and c_ht_a and pd.notna(df_raw.iloc[i][c_ht_h]) and pd.notna(df_raw.iloc[i][c_ht_a]):
                hth = str(df_raw.iloc[i][c_ht_h]).replace(".0", "").strip()
                hta = str(df_raw.iloc[i][c_ht_a]).replace(".0", "").strip()
                if hth and hta:
                    teks_skor += f" (HT {hth}-{hta})"
            skor_list.append(teks_skor)
            status_list.append(raw_status if raw_status else "Finished")
        else:
            skor_list.append("Jadwal Mendatang")
            status_list.append(raw_status if raw_status else "Scheduled")

    df_out["Score"] = skor_list
    df_out["Status"] = status_list
    return df_out


@st.cache_data
def load_schedule_csv():
    """Memuat jadwal Premier League 2026/27 dari folder proyek."""
    kandidat_prioritas = [
        "epl_2026_2027_schedule.csv",
        "schedule_2026_2027.csv",
        "matches_2026_2027.csv",
        "jadwal_2026_2027.csv",
    ]
    for nama in kandidat_prioritas:
        if os.path.exists(nama):
            df_cek = _normalkan_csv_jadwal(pd.read_csv(nama))
            if not df_cek.empty:
                return df_cek, nama

    for nama in sorted(glob.glob("*.csv")):
        if "standing" in nama.lower() or "klasemen" in nama.lower():
            continue
        try:
            df_cek = _normalkan_csv_jadwal(pd.read_csv(nama))
            if not df_cek.empty:
                return df_cek, nama
        except Exception:
            continue

    return pd.DataFrame(), None


def bangun_basis_pengetahuan(df_jadwal):
    """Membentuk basis dokumen dari tiap baris jadwal dan FAQ acuan."""
    dokumen = []
    for _, row in df_jadwal.iterrows():
        round_str = str(row["Round"])
        teks = (
            f"{round_str} | Tanggal: {row['Date']} | Jam: {row['Time']} | "
            f"{row['Home']} vs {row['Away']} | Status: {row['Status']} | Skor: {row['Score']}"
        )
        tokens = [
            t
            for t in re.findall(
                r"[a-z0-9\-:]+",
                f"{row['Home']} {row['Away']} {round_str} {row['Date']} {row['Time']}".lower(),
            )
            if len(t) > 0
        ]
        dokumen.append(
            {
                "tipe": "jadwal",
                "round": round_str.lower(),
                "judul": f"{row['Home']} vs {row['Away']}",
                "teks": teks,
                "katakunci": tokens,
            }
        )

    for faq in FAQ_JADWAL_EPL:
        dokumen.append(
            {
                "tipe": "faq",
                "round": "",
                "judul": faq["topik"],
                "teks": f"[{faq['topik']}] {faq['isi']}",
                "katakunci": faq["kata_kunci"],
            }
        )

    return dokumen


def ambil_konteks_relevan(pertanyaan, dokumen, top_k=10):
    """Mencocokkan matchday spesifik, nama klub, tanggal, atau FAQ."""
    q_low = pertanyaan.lower().strip()
    matchday_nums = re.findall(r"matchday\s*(\d+)", q_low)
    token_q = [t for t in re.findall(r"[a-z0-9\-:]+", q_low) if len(t) > 1]
    kandidat = []

    for doc in dokumen:
        skor = 0
        teks_low = doc["teks"].lower()

        if matchday_nums and doc["tipe"] == "jadwal":
            if any(f"matchday {n}" == doc["round"] for n in matchday_nums):
                skor += 50

        for tok in token_q:
            if tok in teks_low:
                skor += 8 if doc["tipe"] == "jadwal" else 4

        if skor > 0:
            kandidat.append((skor, doc))

    kandidat.sort(key=lambda x: x[0], reverse=True)
    terpilih = [doc for _, doc in kandidat[:top_k]]

    if not terpilih:
        jadwal_saja = [d for d in dokumen if d["tipe"] == "jadwal"]
        terpilih = jadwal_saja[: min(top_k, len(jadwal_saja))]

    return terpilih


def susun_prompt_rag(pertanyaan, konteks_list):
    """Merakit prompt dengan data jadwal yang relevan."""
    blok_konteks = "\n".join(f"- {item['teks']}" for item in konteks_list)
    return (
        "Kamu adalah asisten informasi jadwal pertandingan Premier League 2026/27.\n"
        "Jawab pertanyaan pengguna HANYA berdasarkan DATA JADWAL berikut.\n"
        "Jangan menyebut kata 'CSV' atau nama file dalam jawabanmu.\n"
        "Jika informasi tidak tercantum di DATA JADWAL, katakan bahwa data tidak tersedia.\n"
        "Jangan mengarang skor untuk pertandingan yang berstatus Scheduled / belum dimainkan.\n"
        "Jawab ringkas, jelas, dan faktual dalam bahasa Indonesia.\n\n"
        f"DATA JADWAL:\n{blok_konteks}\n\n"
        f"PERTANYAAN:\n{pertanyaan}"
    )


def ambil_model_groq_tersedia(api_key):
    """Mengambil daftar ID model aktif dari /openai/v1/models milik API key Groq."""
    url = "https://api.groq.com/openai/v1/models"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "User-Agent": "Mozilla/5.0",
        },
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        daftar_id = [
            item.get("id", "")
            for item in data.get("data", [])
            if item.get("id")
            and "whisper" not in item.get("id", "").lower()
            and "guard" not in item.get("id", "").lower()
        ]
        terurut = [m for m in MODEL_PRIORITAS if m in daftar_id]
        for m in daftar_id:
            if m not in terurut:
                terurut.append(m)
        return terurut


def panggil_groq_chat(prompt_rag, api_key):
    """Mengirim prompt ke Groq Chat Completions API menggunakan model aktif yang tersedia."""
    kandidat_model = ambil_model_groq_tersedia(api_key)
    if not kandidat_model:
        kandidat_model = MODEL_PRIORITAS

    url = "https://api.groq.com/openai/v1/chat/completions"
    last_err = None

    for model_name in kandidat_model[:5]:
        payload = {
            "model": model_name,
            "temperature": 0.2,
            "messages": [
                {
                    "role": "system",
                    "content": "Kamu adalah asisten jadwal Premier League yang menjawab hanya berdasarkan data jadwal yang diberikan, tanpa menyebut kata CSV.",
                },
                {
                    "role": "user",
                    "content": prompt_rag,
                },
            ],
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key.strip()}",
                "Content-Type": "application/json",
                "User-Agent": "Mozilla/5.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                hasil = json.loads(resp.read().decode("utf-8"))
                konten = hasil["choices"][0]["message"]["content"] or ""
                konten_bersih = re.sub(r"<think>.*?</think>", "", konten, flags=re.DOTALL).strip()
                return (konten_bersih or konten.strip()), model_name
        except urllib.error.HTTPError as http_err:
            detail_err = http_err.read().decode("utf-8", errors="ignore")
            last_err = f"HTTP {http_err.code}: {detail_err[:160]}"
            continue
        except Exception as err:
            last_err = str(err)
            break

    raise RuntimeError(last_err or "Gagal menghubungi Groq API.")


def jawab_rag(pertanyaan, dokumen, api_key=""):
    """Menjalankan pengambilan konteks, perakitan prompt, lalu generasi via Groq API atau fallback lokal."""
    konteks_terpilih = ambil_konteks_relevan(pertanyaan, dokumen, top_k=10)
    prompt_rag = susun_prompt_rag(pertanyaan, konteks_terpilih)
    konteks_teks = [item["teks"] for item in konteks_terpilih]

    kunci_aktif = (
        (api_key or "").strip()
        or (os.environ.get("GROQ_API_KEY") or "").strip()
        or GROQ_API_KEY_DEFAULT.strip()
    )
    if kunci_aktif:
        try:
            jawaban_llm, model_terpakai = panggil_groq_chat(prompt_rag, api_key=kunci_aktif)
            return jawaban_llm, f"Groq API • {model_terpakai}"
        except Exception as err:
            pesan_err = str(err)

        ringkasan_fallback = "\n".join(f"• {t}" for t in konteks_teks)
        return (
            f"Respons AI belum tersedia ({pesan_err}). Ringkasan jadwal terkait:\n\n{ringkasan_fallback}",
            "Fallback Lokal",
        )

    baris = ["Ringkasan jadwal terkait:"]
    for item in konteks_terpilih:
        baris.append(f"• {item['teks']}")
    return "\n".join(baris), "Konteks Lokal"


def render_match_card(row):
    """Merender satu kartu jadwal pertandingan dengan logo kedua klub."""
    ronde = html.escape(str(row.get("Round", "-")))
    tanggal = html.escape(str(row.get("Date", "-")))
    jam = html.escape(str(row.get("Time", "-")))
    home = str(row.get("Home", "-"))
    away = str(row.get("Away", "-"))
    status = str(row.get("Status", "Scheduled"))
    skor = html.escape(str(row.get("Score", "-")))

    home_esc = html.escape(home)
    away_esc = html.escape(away)
    status_esc = html.escape(status)
    home_logo = html.escape(_logo_url(home))
    away_logo = html.escape(_logo_url(away))
    chip_cls = "status-chip done" if status.lower() == "finished" else "status-chip"

    return (
        "<div class='match-card'>"
        f"<div class='match-top'><span class='match-round'>{ronde}</span>"
        f"<span class='match-meta'>📅 {tanggal} • 🕒 {jam}</span></div>"
        "<div class='teams-row'>"
        f"<div class='team-block'><img class='team-logo' src='{home_logo}' alt='{home_esc}'/>"
        f"<span class='team-name'>{home_esc}</span></div>"
        "<span class='vs-box'>VS</span>"
        f"<div class='team-block away'><span class='team-name'>{away_esc}</span>"
        f"<img class='team-logo' src='{away_logo}' alt='{away_esc}'/></div>"
        "</div>"
        "<div class='match-bottom'>"
        f"<span class='score-text'>{skor}</span>"
        f"<span class='{chip_cls}'>{status_esc}</span>"
        "</div>"
        "</div>"
    )


if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": "Halo! Silakan tanya jadwal pertandingan Premier League 2026/27—misalnya ronde, tanggal, jam main, atau laga klub tertentu.",
            "mode": "Siap",
        }
    ]

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

with st.sidebar:
    st.markdown("### ⚽ EPL 2026/27 • Jadwal")
    st.caption("Asisten Jadwal • Auto Groq Model")
    menu_utama = st.radio(
        "MENU UTAMA",
        ["Jadwal Pertandingan", "Asisten FAQ & RAG"],
        label_visibility="visible",
    )
    cari_klub = st.text_input(
        "Filter nama klub",
        placeholder="Contoh: Arsenal",
    )
    st.caption("Ketik nama klub lalu klik area luar kolom untuk menyaring jadwal.")
    groq_api_key = st.text_input(
        "Groq API Key",
        value=GROQ_API_KEY_DEFAULT,
        type="password",
        placeholder="gsk_...",
    )
    st.caption("Kosongkan GROQ_API_KEY_DEFAULT & kolom input sebelum upload ke LMS.")

df_jadwal, sumber_csv = load_schedule_csv()
if df_jadwal.empty:
    st.error(
        "File jadwal belum ditemukan di folder proyek. "
        "Pastikan file jadwal ada di folder `D:\\uas_sistem_cerdas_pl`."
    )
    st.stop()

dokumen_rag = bangun_basis_pengetahuan(df_jadwal)

total_laga = len(df_jadwal)
jumlah_terjadwal = int((df_jadwal["Status"].str.lower() == "scheduled").sum())
jumlah_selesai = int((df_jadwal["Status"].str.lower() == "finished").sum())
jumlah_ronde = int(df_jadwal["Round"].nunique())

st.markdown(
    "<div class='top-header'>"
    "<div>"
    "<h1 class='main-title'>Jadwal & Asisten Premier League</h1>"
    "<p class='sub-title'>Menampilkan kartu jadwal pertandingan beserta logo klub musim 2026/27.</p>"
    "</div>"
    "<div class='season-badge'>Premier League • 2026/27</div>"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    f"<div class='kpi-grid'>"
    f"<div class='kpi-box'><div class='kpi-title'>TOTAL LAGA</div><div class='kpi-num'>{total_laga} Laga</div><div class='kpi-desc'>Musim 2026/27</div></div>"
    f"<div class='kpi-box'><div class='kpi-title'>SCHEDULED</div><div class='kpi-num'>{jumlah_terjadwal} Laga</div><div class='kpi-desc'>Belum ada skor akhir</div></div>"
    f"<div class='kpi-box'><div class='kpi-title'>FINISHED</div><div class='kpi-num'>{jumlah_selesai} Laga</div><div class='kpi-desc'>Sudah tercatat skor</div></div>"
    f"<div class='kpi-box'><div class='kpi-title'>JUMLAH RONDE</div><div class='kpi-num'>{jumlah_ronde} Ronde</div><div class='kpi-desc'>Matchday musim 2026/27</div></div>"
    f"</div>",
    unsafe_allow_html=True,
)

if menu_utama == "Jadwal Pertandingan":
    df_tampil = df_jadwal.copy()
    if cari_klub.strip():
        q = cari_klub.strip().lower()
        mask = (
            df_tampil["Home"].str.lower().str.contains(q, na=False)
            | df_tampil["Away"].str.lower().str.contains(q, na=False)
        )
        df_tampil = df_tampil[mask]

    st.markdown(
        f"<div class='catalog-count'>Menampilkan {len(df_tampil)} jadwal pertandingan</div>",
        unsafe_allow_html=True,
    )

    if df_tampil.empty:
        st.info("Tidak ada jadwal yang cocok dengan nama klub tersebut.")
    else:
        records = df_tampil.to_dict("records")
        for i in range(0, len(records), 2):
            kol_kiri, kol_kanan = st.columns(2)
            with kol_kiri:
                st.markdown(render_match_card(records[i]), unsafe_allow_html=True)
            if i + 1 < len(records):
                with kol_kanan:
                    st.markdown(render_match_card(records[i + 1]), unsafe_allow_html=True)

else:
    st.markdown(
        "<div class='chat-shell'>"
        "<div style='font-size:1.05rem; font-weight:800; color:#0f172a;'>Asisten Tanya Jawab Jadwal EPL</div>"
        "<div style='font-size:0.84rem; color:#64748b; margin-top:0.15rem;'>Menjawab pertanyaan seputar jadwal pertandingan, ronde, jam main, dan klub musim 2026/27.</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    with st.expander(f"Daftar FAQ & Acuan Jadwal ({len(FAQ_JADWAL_EPL)} topik)"):
        for faq in FAQ_JADWAL_EPL:
            st.markdown(f"**{faq['topik']}:** {faq['isi']}")

    q1, q2, q3, q4 = st.columns(4)
    if q1.button("Jadwal Matchday 6", use_container_width=True):
        st.session_state.pending_question = "Bagaimana jadwal pertandingan pada Matchday 6?"
    if q2.button("Laga Arsenal", use_container_width=True):
        st.session_state.pending_question = "Kapan jadwal pertandingan Arsenal FC, jam berapa, dan siapa lawannya?"
    if q3.button("Status Scheduled vs Finished", use_container_width=True):
        st.session_state.pending_question = "Apa perbedaan pertandingan berstatus Scheduled dan Finished?"
    if q4.button("Reset chat", use_container_width=True):
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": "Riwayat chat direset. Silakan ajukan pertanyaan baru seputar jadwal pertandingan Premier League.",
                "mode": "Siap",
            }
        ]
        st.session_state.pending_question = None
        st.rerun()

    pertanyaan_baru = st.session_state.pending_question
    st.session_state.pending_question = None

    chat_input_val = st.chat_input("Tanya jadwal ronde, tanggal, jam main, atau klub...")
    if chat_input_val and chat_input_val.strip():
        pertanyaan_baru = chat_input_val.strip()

    if pertanyaan_baru:
        jawaban_teks, mode_label = jawab_rag(
            pertanyaan_baru,
            dokumen_rag,
            api_key=groq_api_key,
        )
        st.session_state.chat_messages.append({"role": "user", "content": pertanyaan_baru})
        st.session_state.chat_messages.append(
            {
                "role": "assistant",
                "content": jawaban_teks,
                "mode": mode_label,
            }
        )

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])