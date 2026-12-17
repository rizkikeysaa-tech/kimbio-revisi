import streamlit as st
import pandas as pd
from data import BAB, EXP, BAHAN, KUIS, TEORI_BAB

st.set_page_config(page_title="ChemBio Guide", page_icon="🧪", layout="wide")

st.markdown("""
<style>
.hero{background:linear-gradient(120deg,#123c5a,#1c7c78);color:white;padding:2rem;border-radius:18px;margin-bottom:1rem}
.hero h1{color:white;margin:0}
div[data-testid="stMetric"]{border:1px solid #1c7c7855;border-radius:12px;padding:.8rem}
.stButton>button{border-radius:10px}
</style>
""", unsafe_allow_html=True)

s = st.session_state
s.setdefault("aktivitas", set())
s.setdefault("jawaban_formatif", {})
catat = s.aktivitas.add


def pilih(key):
    bab = st.selectbox("Pilih bab", list(BAB), key=key + "_bab")
    nomor = st.selectbox(
        "Pilih percobaan",
        list(BAB[bab]),
        key=key + "_percobaan",
        format_func=lambda i: f"{i}. {EXP[i]['judul']}"
    )
    return bab, nomor, EXP[nomor]


def home():
    st.markdown(
        '<div class="hero"><h1>🧪 ChemBio Guide</h1>'
        'Interactive Learning Media for Bioorganic Chemistry Practicum</div>',
        unsafe_allow_html=True
    )
    a, b, c = st.columns(3)
    a.metric("Jumlah percobaan", len(EXP))
    b.metric("Bab pembelajaran", len(BAB))
    c.metric("Aktivitas dibuka", len(s.aktivitas))
    st.write(
        "**Alur penggunaan:** pelajari dasar teori dan materi percobaan pada Learn, "
        "ikuti prosedur serta isi tabel pengamatan pada Practice, gunakan Calculate "
        "untuk perhitungan, dan buka Safety sebelum bekerja di laboratorium."
    )
    st.info(
        "Materi aplikasi disusun dengan mengacu pada Penuntun Praktik Bioorganik "
        "Politeknik AKA Bogor dan laporan praktikum contoh. Cocokkan kembali "
        "konsentrasi, volume, waktu, serta ketentuan kerja dengan diktat dan arahan dosen."
    )


def tampilkan_formatif(bab):
    soal_bab = [(i, q) for i, q in enumerate(KUIS) if q[4] == bab]
    if not soal_bab:
        st.info("Soal formatif untuk bab ini belum tersedia.")
        return

    st.subheader(f"Tes Formatif — {bab}")
    st.caption("Pilih satu jawaban untuk setiap soal. Pembahasan akan muncul setelah dijawab.")
    benar = 0
    dijawab = 0

    for idx, (pertanyaan, opsi, kunci, pembahasan, _) in soal_bab:
        pilihan = st.radio(
            pertanyaan,
            opsi,
            index=None,
            key=f"formatif_{bab}_{idx}"
        )
        if pilihan is not None:
            dijawab += 1
            tepat = pilihan == opsi[kunci]
            benar += int(tepat)
            if tepat:
                st.success("Benar. " + pembahasan)
            else:
                st.error(f"Belum tepat. Jawaban yang benar: {opsi[kunci]}. {pembahasan}")

    if dijawab:
        st.metric("Hasil sementara", f"{benar}/{dijawab} benar")


def learn():
    st.header("📘 Learn — Materi Pembelajaran")
    query = st.text_input("Cari materi atau istilah").strip().lower()
    if query:
        hasil = [
            f"- Percobaan {i}: {e['judul']}"
            for i, e in EXP.items()
            if query in str(e).lower()
        ]
        st.markdown("\n".join(hasil) if hasil else "Materi tidak ditemukan. Coba kata kunci lain.")

    bab, nomor, e = pilih("learn")
    catat("Learn")

    st.subheader(f"Dasar Teori — {bab}")
    st.write(TEORI_BAB.get(bab, "Dasar teori untuk bab ini belum tersedia."))

    st.divider()
    st.subheader(f"Percobaan {nomor}. {e['judul']}")
    if e.get("tujuan"):
        st.markdown("**Tujuan**")
        st.write(e["tujuan"])
    if e.get("prinsip"):
        st.markdown("**Prinsip**")
        st.write(e["prinsip"])
    if e.get("reaksi"):
        st.markdown("**Reaksi / Persamaan yang Relevan**")
        st.code(e["reaksi"], language=None)

    tampilkan_formatif(bab)


def practice():
    st.header("🥼 Practice — Panduan Praktikum")
    bab, nomor, e = pilih("practice")
    catat("Practice")

    st.subheader(f"Percobaan {nomor}. {e['judul']}")

    if e.get("tujuan"):
        st.markdown("**Tujuan**")
        st.write(e["tujuan"])
    if e.get("prinsip"):
        st.markdown("**Prinsip**")
        st.write(e["prinsip"])

    if e.get("bahan"):
        st.markdown("**Alat dan Bahan**")
        for item in e["bahan"]:
            st.write(f"• {item}")

    if e.get("langkah"):
        st.markdown("**Cara Kerja**")
        st.caption("Urutan prosedur ditampilkan dalam bentuk tulisan agar mudah diikuti.")
        for i, langkah in enumerate(e["langkah"], 1):
            st.write(f"{i}. {langkah}")

    if e.get("reaksi"):
        st.markdown("**Reaksi / Persamaan yang Relevan**")
        st.code(e["reaksi"], language=None)

    if e.get("catatan"):
        st.warning("Catatan penting: " + e["catatan"])

    st.divider()
    st.subheader("Checklist Persiapan")
    if e.get("bahan"):
        checklist = [st.checkbox(x, key=f"check_{nomor}_{i}") for i, x in enumerate(e["bahan"])]
        if checklist:
            st.progress(sum(checklist) / len(checklist))
    else:
        st.info("Daftar alat dan bahan untuk percobaan ini perlu dilengkapi dari diktat.")

    st.divider()
    st.subheader("Data Pengamatan")
    st.caption("Isi tabel sesuai hasil pengamatan saat praktikum. Kolom dapat ditambah atau diubah.")
    tabel_awal = pd.DataFrame({
        "Sampel / Perlakuan": ["", "", ""],
        "Hasil Pengamatan": ["", "", ""],
        "Keterangan / Interpretasi": ["", "", ""]
    })
    st.data_editor(
        tabel_awal,
        num_rows="dynamic",
        use_container_width=True,
        key=f"tabel_pengamatan_{nomor}"
    )


def angka(label, nilai, fmt="%.4f"):
    return st.number_input(label, value=float(nilai), min_value=0.0, format=fmt)


def hasil(rumus, nama, nilai, satuan):
    st.latex(rumus)
    st.metric(nama, f"{nilai:.2f} {satuan}")
    st.download_button(
        "Unduh hasil",
        f"{nama}: {nilai:.4f} {satuan}",
        file_name="hasil_perhitungan.txt"
    )
    catat("Calculate")


def calculate():
    st.header("🧮 Calculate — Kalkulator Praktikum")
    jenis = st.selectbox(
        "Pilih jenis perhitungan",
        [
            "Bilangan asam dan FFA",
            "Bilangan peroksida",
            "Serat kasar",
            "Titik isoelektrik",
            "Kadar protein (kurva Biuret)",
            "Vitamin C"
        ]
    )

    if jenis == "Bilangan asam dan FFA":
        V = angka("Volume KOH (mL)", 4.90)
        N = angka("Normalitas KOH", .0745)
        m = angka("Bobot sampel (g)", 3.012)
        BM = angka("BM asam lemak (oleat 282; palmitat 256)", 282, "%.1f")
        if m:
            hasil(r"BA=\\frac{V\\,N\\,56{,}1}{m}", "Bilangan asam", V*N*56.1/m, "mg KOH/g")
            st.metric("FFA", f"{V*N*BM/(m*1000)*100:.2f} %")

    elif jenis == "Bilangan peroksida":
        Vs = angka("Volume tiosulfat sampel (mL)", 1.80)
        Vb = angka("Volume blanko (mL)", .37)
        N = angka("Normalitas tiosulfat", .105)
        m = angka("Bobot sampel (g)", 5.0025)
        if m:
            hasil(r"BP=\\frac{(V_s-V_b)\\,N\\,1000}{m}", "Bilangan peroksida", (Vs-Vb)*N*1000/m, "meq O₂/kg")

    elif jenis == "Serat kasar":
        a = angka("Bobot cawan + kertas sebelum (g)", 40.2361)
        b = angka("Bobot setelah oven (g)", 40.6623)
        x = angka("Bobot sampel (g)", 1.0005)
        if x:
            hasil(r"\\%=\\frac{b-a}{x}\\times100", "Serat kasar", (b-a)/x*100, "%")

    elif jenis == "Titik isoelektrik":
        tipe = st.radio("Jenis rantai samping", ["Netral", "Asam", "Basa"], horizontal=True)
        pka1 = angka("pKa1 (COOH)", 2.34, "%.2f")
        pka2 = angka("pKa2 (NH₃⁺)", 9.60, "%.2f")
        pkaR = angka("pKa R", 3.86, "%.2f") if tipe != "Netral" else 0
        x, y = {"Netral": (pka1, pka2), "Asam": (pka1, pkaR), "Basa": (pka2, pkaR)}[tipe]
        hasil(r"pI=\\frac{pK_a+pK_b}{2}", "Titik isoelektrik (pI)", (x+y)/2, "")
        st.caption("Pilih pasangan pKa yang mengapit bentuk bermuatan nol.")

    elif jenis == "Kadar protein (kurva Biuret)":
        konsentrasi = st.text_input("Konsentrasi standar (ppm; pisahkan dengan spasi)", "0 20 40 60 80 100")
        absorbansi = st.text_input("Absorbansi standar (pisahkan dengan spasi)", "")
        As = angka("Absorbansi sampel", 0)
        fp = angka("Faktor pengenceran", 1, "%.0f")
        try:
            X = [float(v) for v in konsentrasi.split()]
            Y = [float(v) for v in absorbansi.split()]
            if len(X) == len(Y) and len(X) >= 3:
                mx, my = sum(X)/len(X), sum(Y)/len(Y)
                sxy = sum((x-mx)*(y-my) for x, y in zip(X, Y))
                sx = sum((x-mx)**2 for x in X)
                sy = sum((y-my)**2 for y in Y)
                if sx and sy:
                    m = sxy/sx
                    b = my-m*mx
                    r = sxy/(sx*sy)**0.5
                    st.write(f"Persamaan: y = {m:.5f}x + {b:.4f}; r = {r:.4f}")
                    st.line_chart(pd.DataFrame({"Konsentrasi (ppm)": X, "Absorbansi": Y}), x="Konsentrasi (ppm)", y="Absorbansi")
                    if m:
                        hasil(r"C=\\frac{A-b}{m}\\times FP", "Kadar protein", (As-b)/m*fp, "ppm")
                    if r < .99:
                        st.warning("Linearitas kurva rendah. Periksa kembali data standar.")
                else:
                    st.error("Data standar harus memiliki variasi konsentrasi dan absorbansi.")
            else:
                st.info("Masukkan minimal tiga pasang data dengan jumlah yang sama.")
        except ValueError:
            st.error("Pastikan semua data berupa angka dan dipisahkan dengan spasi.")

    else:
        std = angka("Massa asam askorbat standar (mg)", 20.4)
        Vs = angka("Volume titran standar terkoreksi blanko (mL)", 5.05)
        V = angka("Volume titran sampel terkoreksi blanko (mL)", 20.6)
        W = angka("Bobot sampel (mg)", 51.3)
        Wr = angka("Bobot rata-rata tablet (mg)", 351.3)
        et = angka("Klaim etiket (mg)", 250)
        if Vs and W and et:
            A = V*std/(20*Vs)*10*Wr/W
            hasil(r"A=\\frac{V\\,a\\,FP\\,W_r}{W_c}", "Vitamin C per tablet", A, "mg")
            st.metric("Terhadap etiket", f"{A/et*100:.2f} %")


def safety():
    st.header("⚠️ Safety — Keselamatan Laboratorium")
    st.info("Gunakan APD sesuai ketentuan laboratorium: jas laboratorium, kacamata keselamatan, sarung tangan, dan sepatu tertutup.")
    st.markdown(
        "**Pertolongan pertama umum:** jika kulit atau mata terkena bahan kimia, "
        "segera bilas dengan air mengalir dan laporkan kepada dosen/laboran. "
        "Jika terhirup, pindahkan ke area berudara segar dan minta bantuan. "
        "Jangan menangani paparan bahan kimia tanpa mengikuti SOP laboratorium.\n\n"
        "**Limbah:** pisahkan limbah sesuai jenisnya dan ketentuan laboratorium; "
        "jangan membuang bahan kimia ke saluran air tanpa instruksi."
    )
    query = st.text_input("Cari informasi bahaya bahan").strip().lower()
    for nama, (ghs, bahaya, aman) in BAHAN.items():
        if query and query in nama.lower():
            with st.expander(f"{nama} — {ghs}"):
                st.write("Bahaya: " + bahaya)
                st.write("Penanganan: " + aman)


MENU = {
    "Home": home,
    "Learn": learn,
    "Practice": practice,
    "Calculate": calculate,
    "Safety": safety
}

st.sidebar.title("🧪 ChemBio Guide")
MENU[st.sidebar.radio("Menu Utama", list(MENU))]()
