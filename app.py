import streamlit as st
import pandas as pd
import numpy as np

# Konfigurasi Halaman
st.set_page_config(page_title="SkalaLab - Asisten Psikometri", page_icon="🧠", layout="wide")

st.title("🧠 SkalaLab: Asisten Konstruksi Alat Ukur Psikologi")
st.markdown("Alat bantu praktikum psikometri untuk mahasiswa psikologi: **Audit Aitem, Uji Reliabilitas, & Norma Hipotetik**.")

# Navigasi Tab
tab1, tab2, tab3 = st.tabs(["1️⃣ Audit Bahasa Aitem", "2️⃣ Reliabilitas & Daya Beda", "3️⃣ Norma Hipotetik"])

# ==========================================
# TAB 1: AUDIT KUALITAS BAHASA AITEM
# ==========================================
with tab1:
    st.header("Cek Kaidah Penulisan Aitem (Acuan Azwar)")
    st.write("Masukkan draf pernyataan skala untuk mendeteksi potensi bias kalimat sebelum *try-out*.")
    
    aitem_input = st.text_area("Tulis draf aitem di sini:", placeholder="Contoh: Saya merasa malas dan sering bermain media sosial saat harus mengerjakan tugas.")
    
    if st.button("Analisis Aitem"):
        if aitem_input.strip() == "":
            st.warning("Silakan masukkan kalimat aitem terlebih dahulu.")
        else:
            st.subheader("Hasil Pemeriksaan:")
            masalah = 0
            
            # Cek Double-Barreled (kata hubung ganda)
            if " dan " in aitem_input.lower() or " atau " in aitem_input.lower():
                st.error("⚠️ **Potensi Double-Barreled (Pernyataan Ganda):** Ditemukan kata hubung 'dan/atau'. Pastikan satu aitem hanya mengukur satu perilaku/indikator saja.")
                masalah += 1
                
            # Cek Extreme Wording (kata mutlak)
            kata_mutlak = ["selalu", "tidak pernah", "pasti", "semua", "mustahil"]
            if any(kata in aitem_input.lower() for kata in kata_mutlak):
                st.warning("⚠️ **Potensi Extreme Wording:** Ditemukan kata mutlak (seperti 'selalu' atau 'tidak pernah'). Kata ini dapat memicu *social desirability bias* dan membuat distribusi skor miring.")
                masalah += 1
                
            # Cek Panjang Kalimat
            jumlah_kata = len(aitem_input.split())
            if jumlah_kata > 20:
                st.info(f"ℹ️ **Kalimat Terlalu Panjang ({jumlah_kata} kata):** Pertimbangkan untuk menyederhanakan kalimat agar tidak membebani pemahaman responden.")
                masalah += 1
                
            if masalah == 0:
                st.success("✅ **Aitem Terlihat Baik:** Tidak ditemukan pelanggaran kaidah dasar penulisan aitem.")

# ==========================================
# TAB 2: UJI RELIABILITAS & DAYA BEDA
# ==========================================
with tab2:
    st.header("Analisis Psikometri (Cronbach's Alpha & Daya Beda)")
    st.write("Unggah file `.csv` berisi skor responden (kolom = aitem, baris = responden). Pastikan skor aitem *unfavorable* sudah di-*reverse*.")
    
    # Fitur buat data simulasi otomatis untuk latihan
    if st.checkbox("Gunakan Data Simulasi Otomatis (100 Responden, 10 Aitem)"):
        np.random.seed(42)
        base = np.random.randint(1, 5, size=(100, 1))
        data_sim = np.clip(base + np.random.randint(-1, 2, size=(100, 10)), 1, 4)
        # Sengaja buat Aitem_9 dan Aitem_10 buruk (acak)
        data_sim[:, 8] = np.random.randint(1, 5, size=100)
        data_sim[:, 9] = np.random.randint(1, 5, size=100)
        df = pd.DataFrame(data_sim, columns=[f"Aitem_{i+1}" for i in range(10)])
    else:
        uploaded_file = st.file_uploader("Unggah file CSV data skor", type=["csv"])
        df = pd.read_csv(uploaded_file) if uploaded_file is not None else None

    if df is not None:
        st.write("Pratinjau Data (5 baris pertama):", df.head())
        
        batas_rix = st.slider("Batas Minimal Daya Beda Aitem (Corrected Item-Total Correlation):", 0.20, 0.40, 0.30, 0.05)
        
        # Fungsi hitung Cronbach's Alpha
        def cronbach_alpha(data):
            k = data.shape[1]
            if k < 2:
                return 0.0
            var_sum = data.var(axis=0, ddof=1).sum()
            total_var = data.sum(axis=1).var(ddof=1)
            return (k / (k - 1)) * (1 - (var_sum / total_var))

        alpha_awal = cronbach_alpha(df)
        
        # Hitung Corrected Item-Total Correlation (rix)
        hasil_aitem = []
        total_skor = df.sum(axis=1)
        
        for col in df.columns:
            skor_tanpa_aitem = total_skor - df[col]
            rix = df[col].corr(skor_tanpa_aitem)
            df_tanpa_col = df.drop(columns=[col])
            alpha_jika_hapus = cronbach_alpha(df_tanpa_col)
            status = "✅ Lolos" if rix >= batas_rix else "❌ Gugur"
            hasil_aitem.append({
                "Kode Aitem": col,
                "Daya Beda (rix)": round(rix, 3),
                "Alpha jika Dihapus": round(alpha_jika_hapus, 3),
                "Status": status
            })
            
        df_hasil = pd.DataFrame(hasil_aitem)
        
        # Tampilkan Metrik Utama
        col1, col2, col3 = st.columns(3)
        col1.metric("Jumlah Responden (N)", len(df))
        col2.metric("Jumlah Aitem Awal", df.shape[1])
        col3.metric("Cronbach's Alpha (α)", f"{alpha_awal:.3f}")
        
        st.subheader("Tabel Seleksi Aitem")
        st.dataframe(df_hasil, use_container_width=True)
        
        # Simulasi Gugurkan Aitem Otomatis
        aitem_lolos = df_hasil[df_hasil["Status"] == "✅ Lolos"]["Kode Aitem"].tolist()
        if len(aitem_lolos) < df.shape[1]:
            alpha_baru = cronbach_alpha(df[aitem_lolos])
            st.info(f"💡 Jika **{df.shape[1] - len(aitem_lolos)} aitem gugur** dibuang, tersisa **{len(aitem_lolos)} aitem final** dengan kenaikan Cronbach's Alpha menjadi **{alpha_baru:.3f}**.")

# ==========================================
# TAB 3: KATEGORISASI NORMA HIPOTETIK
# ==========================================
with tab3:
    st.header("Kalkulator Norma Kategorisasi (Acuan Hipotetik)")
    
    c1, c2, c3 = st.columns(3)
    jml_aitem_final = c1.number_input("Jumlah Aitem Final", min_value=1, value=16)
    skor_min_pilihan = c2.number_input("Skor Terendah Pilihan (misal: 1)", min_value=0, value=1)
    skor_max_pilihan = c3.number_input("Skor Tertinggi Pilihan (misal: 4 atau 5)", min_value=1, value=4)
    
    x_min = jml_aitem_final * skor_min_pilihan
    x_max = jml_aitem_final * skor_max_pilihan
    mean_teoretis = (x_min + x_max) / 2
    sd_teoretis = (x_max - x_min) / 6
    
    st.write(f"**Skor Min ($X_{{min}}$):** {x_min} | **Skor Max ($X_{{max}}$):** {x_max} | **Mean ($\mu$):** {mean_teoretis:.2f} | **SD ($\sigma$):** {sd_teoretis:.2f}")
    
    batas_bawah = mean_teoretis - sd_teoretis
    batas_atas = mean_teoretis + sd_teoretis
    
    norma_data = [
        {"Kategori": "Rendah", "Rumus": "X < (μ - 1σ)", "Rentang Skor": f"X < {batas_bawah:.2f}"},
        {"Kategori": "Sedang", "Rumus": "(μ - 1σ) ≤ X < (μ + 1σ)", "Rentang Skor": f"{batas_bawah:.2f} ≤ X < {batas_atas:.2f}"},
        {"Kategori": "Tinggi", "Rumus": "X ≥ (μ + 1σ)", "Rentang Skor": f"X ≥ {batas_atas:.2f}"}
    ]
    st.table(pd.DataFrame(norma_data))
