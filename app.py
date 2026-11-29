import streamlit as st
import pandas as pd
import numpy as np
import semopy

st.set_page_config(page_title="SkalaLab - Asisten Psikometri", page_icon="🧠", layout="wide")

st.title("🧠 SkalaLab: Asisten Konstruksi Alat Ukur Psikologi")
st.markdown("Alat bantu praktikum psikometri untuk mahasiswa psikologi: **Audit Aitem, Reliabilitas, Norma, & CFA**.")

tab1, tab2, tab3, tab4 = st.tabs([
    "1️⃣ Audit Bahasa Aitem", 
    "2️⃣ Reliabilitas & Daya Beda", 
    "3️⃣ Norma Hipotetik",
    "4️⃣ Validitas Konstruk (CFA)"
])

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
            
            if " dan " in aitem_input.lower() or " atau " in aitem_input.lower():
                st.error("⚠️ **Potensi Double-Barreled (Pernyataan Ganda):** Ditemukan kata hubung 'dan/atau'. Pastikan satu aitem hanya mengukur satu perilaku/indikator saja.")
                masalah += 1
                
            kata_mutlak = ["selalu", "tidak pernah", "pasti", "semua", "mustahil"]
            if any(kata in aitem_input.lower() for kata in kata_mutlak):
                st.warning("⚠️ **Potensi Extreme Wording:** Ditemukan kata mutlak (seperti 'selalu' atau 'tidak pernah'). Kata ini dapat memicu *social desirability bias* dan membuat distribusi skor miring.")
                masalah += 1
                
            jumlah_kata = len(aitem_input.split())
            if jumlah_kata > 20:
                st.info(f"ℹ️ **Kalimat Terlalu Panjang ({jumlah_kata} kata):** Pertimbangkan untuk menyederhanakan kalimat agar tidak membebani pemahaman responden.")
                masalah += 1
                
            if masalah == 0:
                st.success("✅ **Aitem Terlihat Baik:** Tidak ditemukan pelanggaran kaidah dasar penulisan aitem.")

with tab2:
    st.header("Analisis Psikometri (Cronbach's Alpha & Daya Beda)")
    st.write("Unggah file `.csv` berisi skor responden (kolom = aitem, baris = responden).")
    
    if st.checkbox("Gunakan Data Simulasi Otomatis (100 Responden, 10 Aitem)", key="sim_tab2"):
        np.random.seed(42)
        base = np.random.randint(1, 5, size=(100, 1))
        data_sim = np.clip(base + np.random.randint(-1, 2, size=(100, 10)), 1, 4)
        data_sim[:, 8] = np.random.randint(1, 5, size=100)
        data_sim[:, 9] = np.random.randint(1, 5, size=100)
        df = pd.DataFrame(data_sim, columns=[f"Aitem_{i+1}" for i in range(10)])
    else:
        uploaded_file = st.file_uploader("Unggah file CSV data skor", type=["csv"], key="up_tab2")
        df = pd.read_csv(uploaded_file) if uploaded_file is not None else None

    if df is not None:
        with st.expander("🔄 Pengaturan Reverse Scoring (Untuk Aitem Unfavorable)"):
            unfav_cols = st.multiselect("Pilih kolom aitem Unfavorable yang ingin dibalik skornya:", options=df.columns.tolist())
            if unfav_cols:
                c_min, c_max = st.columns(2)
                min_s = c_min.number_input("Skor Minimal Skala (misal: 1)", value=1, key="rev_min")
                max_s = c_max.number_input("Skor Maksimal Skala (misal: 4)", value=4, key="rev_max")
                df = df.copy()
                for col in unfav_cols:
                    df[col] = (min_s + max_s) - df[col]
                st.success(f"Skor berhasil dibalik untuk: {', '.join(unfav_cols)}")

        st.write("Pratinjau Data (5 baris pertama):", df.head())
        
        batas_rix = st.slider("Batas Minimal Daya Beda Aitem (Corrected Item-Total Correlation):", 0.20, 0.40, 0.30, 0.05)
        
        def cronbach_alpha(data):
            k = data.shape[1]
            if k < 2:
                return 0.0
            var_sum = data.var(axis=0, ddof=1).sum()
            total_var = data.sum(axis=1).var(ddof=1)
            return (k / (k - 1)) * (1 - (var_sum / total_var))

        alpha_awal = cronbach_alpha(df)
        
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
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Jumlah Responden (N)", len(df))
        col2.metric("Jumlah Aitem Awal", df.shape[1])
        col3.metric("Cronbach's Alpha (α)", f"{alpha_awal:.3f}")
        
        st.subheader("Tabel Seleksi Aitem")
        st.dataframe(df_hasil, use_container_width=True)
        
        csv_hasil = df_hasil.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Unduh Tabel Hasil Seleksi Aitem (.csv)",
            data=csv_hasil,
            file_name="hasil_seleksi_skalalab.csv",
            mime="text/csv"
        )
        
        aitem_lolos = df_hasil[df_hasil["Status"] == "✅ Lolos"]["Kode Aitem"].tolist()
        if len(aitem_lolos) < df.shape[1]:
            alpha_baru = cronbach_alpha(df[aitem_lolos])
            st.info(f"💡 Jika **{df.shape[1] - len(aitem_lolos)} aitem gugur** dibuang, tersisa **{len(aitem_lolos)} aitem final** dengan kenaikan Cronbach's Alpha menjadi **{alpha_baru:.3f}**.")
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
    
    st.write(rf"**Skor Min ($X_{{min}}$):** {x_min} | **Skor Max ($X_{{max}}$):** {x_max} | **Mean ($\mu$):** {mean_teoretis:.2f} | **SD ($\sigma$):** {sd_teoretis:.2f}")
    
    batas_bawah = mean_teoretis - sd_teoretis
    batas_atas = mean_teoretis + sd_teoretis
    
    norma_data = [
        {"Kategori": "Rendah", "Rumus": "X < (μ - 1σ)", "Rentang Skor": f"X < {batas_bawah:.2f}"},
        {"Kategori": "Sedang", "Rumus": "(μ - 1σ) ≤ X < (μ + 1σ)", "Rentang Skor": f"{batas_bawah:.2f} ≤ X < {batas_atas:.2f}"},
        {"Kategori": "Tinggi", "Rumus": "X ≥ (μ + 1σ)", "Rentang Skor": f"X ≥ {batas_atas:.2f}"}
    ]
    st.table(pd.DataFrame(norma_data))

with tab4:
    st.header("Uji Validitas Konstruk: CFA per Aitem (Model Unidimensional)")
    st.write(r"Mengukur **Factor Loading ($\lambda$)** setiap aitem terhadap variabel laten (konstruk) menggunakan standar *Hair et al.* ($\lambda \ge 0.50$).")
    
    if st.checkbox("Gunakan Data Simulasi CFA (150 Responden, 8 Aitem)", key="sim_cfa"):
        np.random.seed(101)
        faktor_laten = np.random.normal(0, 1, 150)
        data_cfa = {}
        loadings_sim = [0.80, 0.75, 0.85, 0.70, 0.78, 0.82, 0.25, 0.15]
        for idx, lam in enumerate(loadings_sim):
            error = np.random.normal(0, np.sqrt(1 - lam**2), 150)
            skor_kontinu = lam * faktor_laten + error
            data_cfa[f"Aitem_{idx+1}"] = np.clip(np.round(skor_kontinu + 2.5), 1, 4)
        df_cfa = pd.DataFrame(data_cfa)
    else:
        uploaded_cfa = st.file_uploader("Unggah file CSV data skor (minimal 3 aitem, skor sudah di-reverse)", type=["csv"], key="up_cfa")
        df_cfa = pd.read_csv(uploaded_cfa) if uploaded_cfa is not None else None

    if df_cfa is not None:
        df_cfa.columns = [c.strip().replace(" ", "_") for c in df_cfa.columns]
        
        if df_cfa.shape[1] < 3:
            st.error("Analisis CFA membutuhkan minimal 3 kolom aitem.")
        else:
            batas_loading = st.slider("Batas Minimal Standardized Factor Loading (λ):", 0.30, 0.70, 0.50, 0.05)
            
            if st.button("Jalankan Analisis CFA"):
                with st.spinner("Menghitung estimasi parameter CFA..."):
                    try:
                        df_std = (df_cfa - df_cfa.mean()) / df_cfa.std(ddof=1)
                        aitem_list = " + ".join(df_std.columns)
                        model_desc = f"Konstruk =~ {aitem_list}"
                        
                        model = semopy.Model(model_desc)
                        model.fit(df_std)
                        
                        estimates = model.inspect()
                        loadings_df = estimates[estimates["op"] == "~"].copy()
                        
                        hasil_cfa = []
                        for _, row in loadings_df.iterrows():
                            lam = float(row["Estimate"])
                            pval = float(row["p-value"]) if row["p-value"] != "-" else 0.0
                            se = float(row["Std. Err"]) if row["Std. Err"] != "-" else 0.0
                            
                            status_valid = "✅ Valid" if (lam >= batas_loading and pval < 0.05) else "❌ Gugur (Loading Rendah)"
                            hasil_cfa.append({
                                "Kode Aitem": row["lval"],
                                "Factor Loading (λ)": round(lam, 3),
                                "Std. Error": round(se, 3),
                                "p-value": "< 0.001" if pval < 0.001 else round(pval, 4),
                                "Status Validitas": status_valid
                            })
                            
                        df_hasil_cfa = pd.DataFrame(hasil_cfa)
                        
                        stats = semopy.calc_stats(model)
                        cfi = float(stats["CFI"].values[0])
                        tli = float(stats["TLI"].values[0])
                        rmsea = float(stats["RMSEA"].values[0])
                        
                        st.subheader("1. Evaluasi Kecocokan Model (Goodness of Fit)")
                        m1, m2, m3 = st.columns(3)
                        m1.metric("CFI (Target ≥ 0.90)", f"{cfi:.3f}", delta="Fit" if cfi >= 0.90 else "Kurang Fit")
                        m2.metric("TLI (Target ≥ 0.90)", f"{tli:.3f}", delta="Fit" if tli >= 0.90 else "Kurang Fit")
                        m3.metric("RMSEA (Target ≤ 0.08)", f"{rmsea:.3f}", delta="Fit" if rmsea <= 0.08 else "Kurang Fit", delta_color="inverse")
                        
                        st.subheader("2. Muatan Faktor (Factor Loading) per Aitem")
                        st.dataframe(df_hasil_cfa, use_container_width=True)
                        
                        csv_cfa = df_hasil_cfa.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Unduh Tabel Hasil CFA (.csv)",
                            data=csv_cfa,
                            file_name="hasil_cfa_skalalab.csv",
                            mime="text/csv"
                        )
                        
                    except Exception as e:
                        st.error(f"Terjadi kendala konvergensi model CFA: {e}. Pastikan tidak ada kolom dengan nilai konstan (varians = 0).")
