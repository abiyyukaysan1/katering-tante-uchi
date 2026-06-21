import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime
from google import genai
from google.genai import types

# ===================================================================
# KONFIGURASI HALAMAN UTAMA
# ===================================================================
st.set_page_config(
    page_title="Prototipe AI CATERING UCHI",
    page_icon="👩‍🍳",
    layout="wide"
)

# SETUP API KEY (Ambil dari input sidebar untuk keamanan demo)
st.sidebar.title("🔑 API Configuration")
api_key_input = st.sidebar.text_input("Masukkan Gemini API Key:", type="password")

# ===================================================================
# SISTEM DATABASE LOKAL (JSON FILE PERSISTENCE)
# ===================================================================
DB_FILE = "katering_db.json"

# Setelan default jika file database belum pernah dibuat
MENU_DEFAULT = {
    'Paket Catering Rumahan': {'stok': 15, 'harga': 55000, 'status': 'Available'},
    'Nasbox Nasi Kuning': {'stok': 20, 'harga': 27500, 'status': 'Available'},
    'Nasbox Nasi Campur (Daging)': {'stok': 10, 'harga': 27500, 'status': 'Available'},
    'Nasbox Campur (Ayam)': {'stok': 12, 'harga': 25000, 'status': 'Available'},
    'Lontong Cap Gomek Box': {'stok': 8, 'harga': 27500, 'status': 'Available'},
    'Nasi Liwet Komplit Box': {'stok': 10, 'harga': 37500, 'status': 'Available'},
    'Nasbox Urap Komplit': {'stok': 15, 'harga': 27500, 'status': 'Available'},
    'Tumpeng Nasku': {'stok': 5, 'harga': 37500, 'status': 'Available'}
}

def load_database():
    """Fungsi untuk membaca data dari file JSON"""
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    else:
        # Jika file belum ada, buat baru dengan data default
        data_awal = {
            "menu_stok": MENU_DEFAULT,
            "ledger_keuangan": []
        }
        save_database(data_awal["menu_stok"], data_awal["ledger_keuangan"])
        return data_awal

def save_database(menu_stok, ledger_keuangan):
    """Fungsi untuk menyimpan data terbaru ke file JSON"""
    data_to_save = {
        "menu_stok": menu_stok,
        "ledger_keuangan": ledger_keuangan
    }
    with open(DB_FILE, 'w') as f:
        json.dump(data_to_save, f, indent=4)

# Load data pertama kali saat aplikasi dibuka
db_sekarang = load_database()

if 'menu_stok' not in st.session_state:
    st.session_state.menu_stok = db_sekarang["menu_stok"]

if 'ledger_keuangan' not in st.session_state:
    st.session_state.ledger_keuangan = db_sekarang["ledger_keuangan"]

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "Halo! Selamat datang di layanan otomatis CATERING UCHI. 👩‍🍳✨\n\nSilakan tanyakan menu hari ini atau langsung sebutkan pesanan Anda dengan bahasa santai!"}
    ]

# ===================================================================
# SIDEBAR NAVIGATION
# ===================================================================
st.sidebar.markdown("---")
pilihan_halaman = st.sidebar.radio(
    "Pilih Antarmuka / Role:",
    ["Dashboard Internal (Tante Uchi)", "Simulasi WhatsApp Chatbot (Pelanggan)"]
)

# Tombol Tambahan untuk Reset Database jika ingin kembali ke awal saat demo
if st.sidebar.button("🔄 Reset Data ke Default"):
    save_database(MENU_DEFAULT, [])
    st.session_state.menu_stok = MENU_DEFAULT
    st.session_state.ledger_keuangan = []
    st.session_state.chat_history = [st.session_state.chat_history[0]]
    st.success("Database berhasil di-reset!")
    st.rerun()

# ===================================================================
# INTERFACES 1: DASHBOARD UTAMA
# ===================================================================
if pilihan_halaman == "Dashboard Internal (Tante Uchi)":
    st.title("👩‍🍳 Dashboard CATERING UCHI")
    st.write("Halaman internal pengelolaan stok dan keuangan permanen.")
    st.markdown("---")
    
    col1, col2 = st.columns([3, 2])
    with col1:
        st.subheader("📦 Monitoring Ketersediaan Produk (Real-time)")
        df_stok = pd.DataFrame.from_dict(st.session_state.menu_stok, orient='index').reset_index()
        df_stok.columns = ['Nama Menu', 'Stok Tersisa', 'Harga', 'Status']
        st.dataframe(df_stok, use_container_width=True)
        
    with col2:
        st.subheader("✏️ Input Stok Sore Hari")
        with st.form("form_update_stok"):
            menu_terpilih = st.selectbox("Pilih Menu:", list(st.session_state.menu_stok.keys()))
            jumlah_stok_baru = st.number_input("Jumlah Porsi:", min_value=0, value=10)
            if st.form_submit_button("Update Stok"):
                st.session_state.menu_stok[menu_terpilih]['stok'] = jumlah_stok_baru
                st.session_state.menu_stok[menu_terpilih]['status'] = 'Available' if jumlah_stok_baru > 3 else ('Hampir Habis' if jumlah_stok_baru > 0 else 'Habis')
                
                # Simpan perubahan stok ke database file JSON
                save_database(st.session_state.menu_stok, st.session_state.ledger_keuangan)
                st.success(f"Stok {menu_terpilih} berhasil diupdate secara permanen!")
                st.rerun()

    st.markdown("---")
    st.subheader("💵 Modul Keuangan Digital (Digital Ledger)")
    if st.session_state.ledger_keuangan:
        df_ledger = pd.DataFrame(st.session_state.ledger_keuangan)
        total_omset_masuk = df_ledger['Total Harga'].sum()
        st.metric("Total Seluruh Pesanan (Omset)", f"Rp {total_omset_masuk:,}")
        st.dataframe(df_ledger, use_container_width=True)
    else:
        st.info("Belum ada transaksi masuk.")

# ===================================================================
# INTERFACES 2: SIMULASI CHATBOT WITH API
# ===================================================================
elif pilihan_halaman == "Simulasi WhatsApp Chatbot (Pelanggan)":
    st.title("💬 WhatsApp AI Assistant - CATERING UCHI")
    st.markdown("---")
    
    for pesan in st.session_state.chat_history:
        with st.chat_message(pesan["role"]):
            st.markdown(pesan["content"])
            
    if input_user := st.chat_input("Ketik pesan Anda di sini..."):
        st.session_state.chat_history.append({"role": "user", "content": input_user})
        with st.chat_message("user"):
            st.markdown(input_user)
            
        if not api_key_input:
            respon_asisten = "⚠️ **Sistem: Silakan masukkan Gemini API Key Anda di sidebar sebelah kiri terlebih dahulu untuk mengaktifkan AI.**"
        else:
            try:
                client = genai.Client(api_key=api_key_input)
                
                konteks_stok = ""
                for k, v in st.session_state.menu_stok.items():
                    konteks_stok += f"- {k}: Harga Rp{v['harga']}, Sisa Stok {v['stok']} porsi (Status: {v['status']})\n"
                
                prompt_sistem = f"""
                Anda adalah asisten WhatsApp otomatis untuk 'CATERING UCHI'. Tugas Anda melayani pelanggan dengan ramah, sopan, dan efisien.
                Berikut data stok menu hari ini:
                {konteks_stok}
                
                ATURAN UTAMA:
                1. Jika pelanggan bertanya menu, berikan daftar menu beserta harga dan sisa porsinya dengan rapi.
                2. Jika pelanggan ingin memesan, periksa apakah nama menu COCOK dengan data di atas dan periksa apakah STOK MENCUKUPI.
                3. Cari tahu apakah pelanggan menyebutkan nama mereka di dalam chat (misal: "saya kaixzy", "nama saya budi", "dari roni"). Jika tidak ada nama yang disebutkan secara eksplisit, gunakan nama default: "Pelanggan WhatsApp".
                4. Jika stok cukup, Anda HARUS merespon dengan mengawali teks menggunakan format kode khusus: 
                   [ORDER_OK: Nama Menu | Jumlah | Nama Pelanggan] 
                   lalu diikuti kalimat konfirmasi ramah dan total harganya.
                   
                   PENTING: 
                   - Di bagian 'Jumlah', HANYA TULIS ANGKANYA SAJA! Dilarang menambahkan kata 'porsi'.
                   - Contoh jika kaixzy pesan: [ORDER_OK: Nasbox Nasi Kuning | 10 | kaixzy]
                   - Contoh jika tanpa menyebutkan nama: [ORDER_OK: Nasbox Nasi Kuning | 2 | Pelanggan WhatsApp]
                5. Jika stok habis atau tidak cukup, tolak dengan halus dan tawarkan menu alternatif yang masih Available.
                """
                
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=input_user,
                    config=types.GenerateContentConfig(system_instruction=prompt_sistem)
                )
                
                respon_asisten = response.text
                
                if "[ORDER_OK:" in respon_asisten:
                    data_mentah = respon_asisten.split("[ORDER_OK:")[1].split("]")[0]
                    
                    # Memisah 3 parameter: Menu, Jumlah, dan Nama Pelanggan
                    nama_menu_order, porsi_mentah, nama_pelanggan = data_mentah.split("|")
                    nama_menu_order = nama_menu_order.strip()
                    nama_pelanggan = nama_pelanggan.strip()
                    
                    porsi_bersih = porsi_mentah.lower().replace("porsi", "").replace("pack", "").replace("box", "").strip()
                    porsi = int(porsi_bersih)
                    
                    if nama_menu_order in st.session_state.menu_stok:
                        st.session_state.menu_stok[nama_menu_order]['stok'] -= porsi
                        sisa = st.session_state.menu_stok[nama_menu_order]['stok']
                        st.session_state.menu_stok[nama_menu_order]['status'] = 'Available' if sisa > 3 else ('Hampir Habis' if sisa > 0 else 'Habis')
                        
                        total = st.session_state.menu_stok[nama_menu_order]['harga'] * porsi
                        
                        # Menyimpan nama pelanggan asli hasil deteksi AI ke dalam ledger
                        st.session_state.ledger_keuangan.append({
                            'Tanggal': datetime.now().strftime("%Y-%m-%d %H:%M"),
                            'Pelanggan': nama_pelanggan,
                            'Menu': nama_menu_order,
                            'Jumlah': porsi,
                            'Total Harga': total,
                            'Status Bayar': 'Belum Bayar'
                        })
                        
                        save_database(st.session_state.menu_stok, st.session_state.ledger_keuangan)
                    
                    respon_asisten = respon_asisten.replace(f"[ORDER_OK: {data_mentah}]", "").strip()
                    respon_asisten = respon_asisten.replace(f"[ORDER_OK:{data_mentah}]", "").strip()
                    
            except Exception as e:
                respon_asisten = f"🤖 Maaf, terjadi gangguan pada koneksi AI. Error: {str(e)}"
                
        st.session_state.chat_history.append({"role": "assistant", "content": respon_asisten})
        with st.chat_message("assistant"):
            st.markdown(respon_asisten)
            st.rerun()