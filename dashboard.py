import streamlit as st
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium
import random
from datetime import datetime

# --- Konfigurasi Halaman Command Center ---
st.set_page_config(
    page_title="Kendari LightMap - Dishub Command Center",
    page_icon="🗺️",
    layout="wide"
)

# --- Judul Aplikasi ---
st.title("🗺️ Kendari LightMap: Dashboard Pengawasan PJU")
st.markdown("**Sistem Informasi Geografis & Clustering Kondisi Penerangan Jalan Umum (PJU) Kota Kendari**")
st.divider()

# =========================================================
# SIMULASI GENERATE DATA MATANG (BERDASARKAN STRUKTUR EXCEL ANDA & PENJELASAN FIGMA)
# =========================================================
@st.cache_data
def load_kendari_data():
    # Koordinat jalan fokus di Kendari sesuai deskripsi user
    jalan_fokus = [
        {"nama": "Jl. Ahmad Yani (Wua-Wua)", "lat": -3.9825, "lon": 122.5150, "status": "Merah", "klaster": "Prioritas Utama"},
        {"nama": "Jl. Kapten Pierre Tendean", "lat": -4.0150, "lon": 122.5220, "status": "Merah", "klaster": "Prioritas Utama"},
        {"nama": "Jl. Brigjen Katamso (Baruga)", "lat": -4.0280, "lon": 122.5050, "status": "Kuning", "klaster": "Prioritas Utama"},
        {"nama": "Gerbang Kota Kendari", "lat": -4.0410, "lon": 122.4920, "status": "Merah", "klaster": "Prioritas Utama"},
        {"nama": "Jl. MT Haryono", "lat": -3.9910, "lon": 122.5210, "status": "Hijau", "klaster": "Kondisi Aman"},
        {"nama": "Jl. Edi Sabara (Bypass)", "lat": -3.9680, "lon": 122.5380, "status": "Kuning", "klaster": "Pemeliharaan Rutin"},
        {"nama": "Jl. Sultan Hasanuddin", "lat": -3.9520, "lon": 122.5530, "status": "Hijau", "klaster": "Kondisi Aman"},
        {"nama": "Jl. RE Martadinata", "lat": -3.9450, "lon": 122.5680, "status": "Hijau", "klaster": "Kondisi Aman"},
    ]
    return pd.DataFrame(jalan_fokus)

df_lightmap = load_kendari_data()

# =========================================================
# LAYOUT UTAMA: ATAS (MAP VIEW & K-MEANS CLUSTERING PANEL)
# =========================================================
kolom_peta, kolom_kmeans = st.columns([2, 1])  # Rasio 2:1 agar peta di tengah mendominasi

with kolom_peta:
    st.subheader("📍 Komponen Pertama: GIS Map View (Kota Kendari)")
    st.caption("Klik pin untuk melihat detail jalan dan status perbaikan.")
    
    # Inisialisasi Peta Tengah (Titik pusat di Kota Kendari)
    peta_kendari = folium.Map(location=[-3.9980, 122.5150], zoom_start=13, tiles="OpenStreetMap")
    
    # Logika Warna Pin Otomatis
    for _, row in df_lightmap.iterrows():
        if row['status'] == 'Hijau':
            warna_pin = 'green'
            icon_pju = 'ok-sign'
        elif row['status'] == 'Kuning':
            warna_pin = 'orange'
            icon_pju = 'warning-sign'
        else:
            warna_pin = 'red'
            icon_pju = 'remove-sign'
            
        # Pasang Marker Pin ke Peta
        folium.Marker(
            location=[row['lat'], row['lon']],
            popup=f"<b>{row['nama']}</b><br>Status: {row['status']}<br>Klaster: {row['klaster']}",
            tooltip=row['nama'],
            icon=folium.Icon(color=warna_pin, icon=icon_pju)
        ).add_to(peta_kendari)
        
    # Render peta folium ke dalam Streamlit
    st_folium(peta_kendari, width="100%", height=450, returned_objects=[])

with kolom_kmeans:
    st.subheader("📊 Komponen Kedua: Panel Hasil Clustering K-Means")
    st.caption("Hasil pembagian wilayah kerawanan kerusakan lampu.")
    
    # Olah Data Agregat untuk Pie Chart (Matang)
    df_cluster_count = df_lightmap['klaster'].value_counts().reset_index()
    df_cluster_count.columns = ['Klaster Kerawanan', 'Jumlah Titik']
    
    # Warna khusus agar sesuai dengan tema urgensi
    warna_klaster = {
        'Prioritas Utama': '#DC3545',     # Merah
        'Pemeliharaan Rutin': '#FFC107',  # Kuning/Orange
        'Kondisi Aman': '#28A745'         # Hijau
    }
    
    fig_pie = px.pie(
        df_cluster_count, 
        values='Jumlah Titik', 
        names='Klaster Kerawanan',
        color='Klaster Kerawanan',
        color_discrete_map=warna_klaster,
        hole=0.4
    )
    fig_pie.update_layout(showlegend=True, margin=dict(t=10, b=10, l=10, r=10), height=250)
    st.plotly_chart(fig_pie, use_container_width=True)
    
    # Ringkasan Teks Rekomendasi untuk Kepala Dinas / Admin
    st.markdown("##### 📋 Rekomendasi Mobilisasi Tim:")
    total_prioritas = len(df_lightmap[df_lightmap['klaster'] == 'Prioritas Utama'])
    st.error(f"🚨 **{total_prioritas} Wilayah** masuk *Prioritas Utama* (Ahmad Yani, Tendean, Baruga, Gerbang Kota). Butuh intervensi armada teknisi hari ini!")

st.divider()

# =========================================================
# LAYOUT UTAMA: BAWAH (LIVE TICKETING FEED & INTERNAL API SENSOR)
# =========================================================
st.subheader("🚨 Komponen Ketiga: Live Ticketing Feed & Dashboard Aduan Masyarakat")
st.caption("Sinkronisasi otomatis antara laporan warga dan 6 panel cerdas Dishub Kendari.")

# Data Simulasi Live Feed Siap Saji
data_tiket = [
    {
        "Waktu": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Sumber Data": "Aduan Warga (Mobile)",
        "Lokasi / Koordinat": "Jl. Kapt. P. Tendean (-4.0150, 122.5220)",
        "Deskripsi Kerusakan": "Lampu padam total di dekat pertigaan, rawan begal",
        "Lampiran Foto": "📸 Terlampir (Figma ID: IMG_002)",
        "Status Antrean": "Dalam Antrean"
    },
    {
        "Waktu": datetime.now().strftime("%Y-%m-%d %H:%G"),
        "Sumber Data": "Panel Cerdas 02 (Dishub API)",
        "Lokasi / Koordinat": "Gerbang Kota Kendari (-4.0410, 122.4920)",
        "Deskripsi Kerusakan": "Drop Tegangan Arus Bawah (Sensor Tegangan Mati)",
        "Lampiran Foto": "🤖 Sensor Log Sistem",
        "Status Antrean": "Selesai Disposisi"
    },
    {
        "Waktu": datetime.now().strftime("%Y-%m-%d %H:15"),
        "Sumber Data": "Aduan Warga (Website)",
        "Lokasi / Koordinat": "Jl. Brigjen Katamso (Baruga)",
        "Deskripsi Kerusakan": "Tiang miring akibat tertabrak truk pengangkut",
        "Lampiran Foto": "📸 Terlampir (Figma ID: IMG_009)",
        "Status Antrean": "Tim Menuju Lokasi"
    },
]

df_tiket = pd.DataFrame(data_tiket)

# Tampilkan dalam bentuk tabel interaktif yang bersih dan siap saji
st.dataframe(
    df_tiket, 
    use_container_width=True,
    column_config={
        "Status Antrean": st.column_config.SelectboxColumn(
            "Status Antrean",
            options=["Dalam Antrean", "Tim Menuju Lokasi", "Selesai Disposisi"],
            required=True,
        )
    }
)