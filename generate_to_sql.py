import streamlit as st
import pandas as pd
import random
import time
import sqlite3
from datetime import datetime

st.set_page_config(page_title="Data Generator Engine Only", layout="centered")

# Database Initialization
DB_NAME = "simulasi_toko.db"

def inisialisasi_database():
    """Membuat tabel transaksi_elektronik dengan id_transaksi sebagai TEXT (Bukan lagi autoincrement integer)"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transaksi_elektronik (
            id_transaksi TEXT PRIMARY KEY,
            waktu_transaksi TEXT,
            user_id TEXT,
            kategori TEXT,
            produk TEXT,
            harga INTEGER,
            jumlah_beli INTEGER,
            nilai_diskon INTEGER,
            total_bayar INTEGER,
            daerah TEXT,
            metode_pengiriman TEXT,
            status_transaksi TEXT,
            review TEXT
        );
    """)
    conn.commit()
    conn.close()

def generate_mock_data(jumlah_baris):
    """Fungsi otomatisasi menyuntikkan data acak ke SQLite dengan ID Transaksi mirip E-Commerce asli"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Ambil total data saat ini untuk basis counter ID transaksi
    cursor.execute("SELECT COUNT(*) FROM transaksi_elektronik")
    total_existing = cursor.fetchone()[0]
    
    kategori_pool = ['Handphone', 'Laptop', 'Tablet', 'TV', 'AC', 'Kulkas', 'Kipas', 'Komputer', 'Aksesoris']
    daerah_pool = ['Jakarta', 'Bandung', 'Surabaya', 'Medan', 'Makassar','Palembang','Bali','Banten','Balikpapan','Padang','Lampung']
    kurir_pool = ['Reguler', 'Kargo', 'Instant']
    
    # --- KUNCI BIAS DISTRIBUSI: MEMBUAT BOBOT ACAK DINAMIS PER SESI GENERATE ---
    bobot_kategori = [random.randint(5, 50) for _ in range(len(kategori_pool))]
    bobot_daerah = [random.randint(5, 50) for _ in range(len(daerah_pool))]
    
    produk_catalog = {
        'Handphone': [
            ('Apple iPhone 15', 14500000), ('Apple iPhone 15 Pro', 19000000), ('Apple iPhone 15 Pro Max', 23000000), ('Apple iPhone 14', 12000000), ('Apple iPhone 13', 10000000),
            ('Samsung Galaxy S24', 13500000), ('Samsung Galaxy S24 Ultra', 21500000), ('Samsung Galaxy A55', 6000000), ('Samsung Galaxy A35', 4800000), ('Samsung Galaxy Z Fold6', 26000000),
            ('Xiaomi 14', 12000000), ('Xiaomi Redmi Note 13 Pro', 4300000), ('Xiaomi Poco F6', 5500000), ('Xiaomi Redmi 13C', 1500000), ('Oppo Reno 11 Pro', 8500000),
            ('Vivo V30 Pro', 9000000), ('Realme GT 6', 7500000), ('Asus ROG Phone 8', 16000000), ('Infinix GT 20 Pro', 4100000), ('Sony Xperia 1 VI', 20000000)
        ],
        'Laptop': [
            ('Apple MacBook Air M2', 15000000), ('Apple MacBook Air M3', 17500000), ('Apple MacBook Pro M3', 25000000), ('Asus Zenbook 14 OLED', 14000000), ('Asus Vivobook Go 14', 6000000),
            ('Asus ROG Strix G16', 22000000), ('Lenovo Ideapad Slim 3', 6500000), ('Lenovo Yoga Slim 7', 16000000), ('Lenovo Legion Slim 5', 19500000), ('HP Pavilion 14', 9000000),
            ('HP Victus 16', 14500000), ('Acer Aspire 5', 7000000), ('Acer Swift Go 14', 11500000), ('Acer Predator Helios', 24000000), ('Dell Inspiron 14', 9500000),
            ('Dell XPS 13', 28000000), ('MSI Modern 14', 7500000), ('MSI Cyborg 15', 13000000), ('Axioo MyBook Hype', 4000000), ('Huawei MateBook D14', 8500000)
        ],
        'Tablet': [
            ('Apple iPad 10th Gen', 6500000), ('Apple iPad Air M2', 11000000), ('Apple iPad Pro M4', 18500000), ('Apple iPad Mini 6', 9000000), ('Samsung Galaxy Tab S9', 12500000),
            ('Samsung Galaxy Tab S9 Ultra', 19000000), ('Samsung Galaxy Tab A9+', 3500000), ('Xiaomi Pad 6', 5000000), ('Xiaomi Redmi Pad SE', 2000000), ('Oppo Pad Air', 3800000),
            ('Huawei MatePad 11', 6500000), ('Huawei MatePad SE', 2500000), ('Lenovo Tab M10', 2800000), ('Advan Sketsa 3', 2100000), ('Realme Pad Mini', 2300000)
        ],
        'TV': [
            ('Samsung Smart TV 32 Inch', 2600000), ('Samsung UHD 4K 43 Inch', 4800000), ('Samsung QLED 4K 55 Inch', 9500000), ('Samsung Neo QLED 65 Inch', 18000000), ('LG LED TV 32 Inch', 2400000),
            ('LG UHD 4K 50 Inch', 5600000), ('LG OLED C3 55 Inch', 19500000), ('Sony Bravia 4K 43 Inch', 6800000), ('Sony Bravia OLED 55 Inch', 21000000), ('Xiaomi Google TV 32 Inch', 1900000),
            ('Xiaomi Google TV 43 Inch', 3400000), ('Xiaomi Google TV A Pro 55', 5300000), ('Polytron LED TV 32 Inch', 2100000), ('Polytron Smart TV 43 Inch', 3700000), ('TCL Google TV 40 Inch', 2900000)
        ],
        'AC': [
            ('Panasonic Standar 0.5 PK', 3200000), ('Panasonic Inverter 1 PK', 5400000), ('Daikin Flash Inverter 0.5 PK', 4300000), ('Daikin Multi-S 2 Koneksi', 11000000), ('Sharp Sayonara Denki 0.5 PK', 3400000),
            ('Sharp Plasmacluster 1 PK', 4800000), ('LG Dual Inverter 0.5 PK', 3900000), ('LG Eco Inverter 1.5 PK', 6200000), ('Gree Standar C3 0.5 PK', 3100000), ('Gree Inverter F1 1 PK', 5100000),
            ('Samsung Alpha Inverter 0.5 PK', 3600000), ('Aqua Standard 0.5 PK', 2700000), ('Changhong Standar 0.5 PK', 2500000), ('Midea Low Watt 0.5 PK', 2800000), ('Polytron Neuva Ice 1 PK', 3900000)
        ],
        'Kulkas': [
            ('Sharp 1 Pintu Kirei', 1900000), ('Sharp 2 Pintu Grand Vetro', 3500000), ('Samsung 2 Pintu Digital Inverter', 4200000), ('Samsung Side by Side 647L', 12500000), ('LG 2 Pintu Smart Inverter', 3900000),
            ('LG Multi Air Flow 4 Pintu', 14000000), ('Polytron Belleza Varia 1 Pintu', 2100000), ('Polytron Belleza 3 2 Pintu', 3300000), ('Panasonic 2 Pintu Prime Fresh', 5500000), ('Aqua 1 Pintu Slim Design', 1700000),
            ('Aqua 2 Pintu No Frost', 2900000), ('Toshiba 2 Pintu Inverter', 3700000), ('Midea Portable Fridge', 1200000), ('Hitachi Side by Side Luxury', 18000000), ('Electrolux NutriFresh 2 Pintu', 6800000)
        ],
        'Kipas': [
            ('Miyako Stand Fan 16 Inch', 300000), ('Miyako Desk Fan 12 Inch', 220000), ('Cosmos Stand Fan Twino', 320000), ('Cosmos Wall Fan 16 Inch', 290000), ('Sekai High Velocity 2 in 1', 400000),
            ('Sekai Industrial Wall Fan', 650000), ('Maspion Stand Fan 16 Inch', 380000), ('Maspion Ceiling Fan 56 Inch', 550000), ('Regency Tornado Stand 16', 580000), ('Panasonic Stand Fan Executive', 950000),
            ('Panasonic Wall Fan Remote', 850000), ('GMC Desk Fan 12 Inch', 170000), ('Sanex Kipas Dinding 16', 190000), ('Vornado Turbo Fan 10 Inch', 250000), ('Advance Kipas Besi 3 in 1', 350000)
        ],
        'Komputer': [
            ('ASUS ROG ASUS G15 Gaming PC', 18500000), ('MSI MAG Infinite S3', 15000000), ('Lenovo IdeaCentre Gaming 5', 13000000), ('HP Pavilion Gaming Desktop', 12500000), ('Apple iMac M3 24 Inch', 24500000),
            ('Apple Mac Mini M3 Base', 10500000), ('Apple Mac Studio M2 Max', 38000000), ('PC Rakitan Core i5 Kantor', 5500000), ('PC Rakitan Ryzen 5 Gaming', 8500000), ('PC Rakitan Ryzen 7 Rendering', 16000000),
            ('Dell OptiPlex SFF Bisnis', 9500000), ('Acer Aspire Desktop TC', 6800000), ('Digital Alliance Core D4', 4800000), ('Mini PC Beelink Ryzen 7', 6200000), ('Mini PC Intel NUC Pro', 7500000)
        ],
        'Aksesoris': [
            ('Logitech G Pro X Wireless Mouse', 1900000), ('Logitech K120 USB Keyboard', 140000), ('Razer BlackWidow V4 Mechanical', 2400000), ('Razer DeathAdder Essential', 280000), ('Corsair Virtuoso Wireless Headset', 3200000),
            ('HyperX SoloCast USB Microphone', 950000), ('Anker PowerBank 20000mAh 22.5W', 450000), ('Anker GaNPrime Charger 65W', 600000), ('Ugreen Kabel Data C to C 100W', 85000), ('Ugreen USB-C HUB 6 in 1', 350000),
            ('SanDisk Ultra MicroSD 128GB', 190000), ('Samsung EVO Plus SD Card 256GB', 420000), ('WD My Passport HDD 1TB', 950000), ('Samsung T7 Portable SSD 1TB', 1750000), ('Fantech Cruiser WG11 Mouse', 90000)
        ]
    }

    temp_data_list = []
    batas_keberuntungan = random.randint(10, 90) 

    for i in range(jumlah_baris):
        uid = f"USER-{random.randint(1001, 2000)}"
        
        # Generator waktu transaksi acak
        bulan = random.randint(1, 6)
        hari = random.randint(1, 28)
        jam = random.randint(0, 23)
        menit = random.randint(0, 59)
        waktu = f"2026-{bulan:02d}-{hari:02d} {jam:02d}:{menit:02d}:00"
        
        counter_id = 100000 + total_existing + i + 1
        id_transaksi = f"TRX-2026{bulan:02d}{hari:02d}-{counter_id}"
        
        kategori = random.choices(kategori_pool, weights=bobot_kategori, k=1)[0]
        daerah = random.choices(daerah_pool, weights=bobot_daerah, k=1)[0]
        
        item_terpilih = random.choice(produk_catalog[kategori])
        nama_produk = item_terpilih[0]
        harga = item_terpilih[1]
        
        kurir = random.choice(kurir_pool)
        
        angka_dadu = random.randint(1, 100)
        if angka_dadu <= batas_keberuntungan:
            status = 'Selesai'
        else:
            status = 'Dibatalkan'
        
        qty = random.randint(1, 2)
        
        diskon_per_unit = 0
        if harga > 5000000:
            diskon_per_unit = random.choice([0, 100000, 250000])
        elif harga > 1000000:
            diskon_per_unit = random.choice([0, 50000])
            
        total_diskon = diskon_per_unit * qty
        total_bayar = (harga * qty) - total_diskon
        
        if status == 'Selesai':
            bintang_count = random.choice([3, 4, 5, 5, 5])
            review = "⭐" * bintang_count
        else:
            review = ""
            
        temp_data_list.append((
            id_transaksi, waktu, uid, kategori, nama_produk, harga, qty, total_diskon, total_bayar, daerah, kurir, status, review
        ))
        
    temp_data_list.sort(key=lambda x: x[1])
    
    cursor.executemany("""
        INSERT INTO transaksi_elektronik (
            id_transaksi, waktu_transaksi, user_id, kategori, produk, harga, 
            jumlah_beli, nilai_diskon, total_bayar, daerah, 
            metode_pengiriman, status_transaksi, review
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, temp_data_list)
    
    conn.commit()
    conn.close()

def hapus_semua_data():
    """Mengosongkan isi tabel"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transaksi_elektronik")
    conn.commit()
    conn.close()

# Inisialisasi skema tabel saat pertama dibuka
inisialisasi_database()

# UI Layout
st.title("Automated Data Generator & Storage Engine")
st.markdown("Generate data untuk transaksi toko elektronik")

st.markdown("---")

# Kontrol Panel Utama
col1, col2 = st.columns(2)

with col1:
    jumlah_data = st.number_input("Jumlah Log Transaksi yang Ingin Dibuat:", min_value=10, max_value=10000, value=500, step=100)
    if st.button("Generate & Store Data Baru", type="primary", use_container_width=True):
        with st.spinner("Sedang menyuntikkan data..."):
            generate_mock_data(jumlah_data)
        st.success(f"Berhasil menambahkan {jumlah_data} baris transaksi baru!")
        time.sleep(1)
        st.rerun()

with col2:
    conn = sqlite3.connect(DB_NAME)
    total_baris_sekarang = conn.execute("SELECT COUNT(*) FROM transaksi_elektronik").fetchone()[0]
    conn.close()
    
    st.metric(label="TOTAL RECORD DI DATABASE SAAT INI", value=f"{total_baris_sekarang:,} Baris")
    
    if st.button("Kosongkan Seluruh Record Database", use_container_width=True):
        hapus_semua_data()
        st.warning("Seluruh isi database telah dibersihkan secara permanen!")
        time.sleep(1)
        st.rerun()

st.markdown("---")

# Preview Terbatas
st.subheader("Data Storage Preview (20 Data Terbaru)")
conn = sqlite3.connect(DB_NAME)
preview_df = pd.read_sql_query("SELECT * FROM transaksi_elektronik ORDER BY waktu_transaksi DESC LIMIT 20", conn)
conn.close()

if not preview_df.empty:
    st.dataframe(preview_df, use_container_width=True, hide_index=True)
else:
    st.info("Database kosong. Masukkan jumlah data lalu klik tombol 'Generate & Store Data Baru'.")