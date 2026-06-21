import streamlit as st
import pandas as pd
from datetime import datetime

# ===================================================================
# KONFIGURASI HALAMAN UTAMA
# ===================================================================
st.set_page_config(
    page_title="Prototipe AI Catering Tante Uchi",
    page_icon="👩‍🍳",
    layout="wide"
)

# ===================================================================
# INISIALISASI DATABASE SEMENTARA (SESSION STATE)
# ===================================================================
# Mengubah menu mengikuti daftar harga terbaru yang diberikan user
if 'menu_stok' not in st.session_state:
    st.session_state.menu_stok = {
        'Paket Catering Rumahan': {'stok': 15, 'harga': 55000, 'status': 'Available'},
        'Nasbox Nasi Kuning': {'stok': 20, 'harga': 27500, 'status': 'Available'},
        'Nasbox Nasi Campur (Daging)': {'stok': 10, 'harga': 27500, 'status': 'Available'},
        'Nasbox Campur (Ayam)': {'stok': 12, 'harga': 25000, 'status': 'Available'},
        'Lontong Cap Gomek Box': {'stok': 8, 'harga': 27500, 'status': 'Available'},
        'Nasi Liwet Komplit Box': {'stok': 10, 'harga': 37500, 'status': 'Available'},
        'Nasbox Urap Komplit': {'stok': 15, 'harga': 27500, 'status': 'Available'},
        'Tumpeng Nasku': {'stok': 5, 'harga': 37500, 'status': 'Available'}
    }

if 'ledger_keuangan' not in st.session_state:
    # Contoh transaksi awal untuk kebutuhan demo agar ledger tidak kosong
    st.session_state.ledger_keuangan = [
        {
            'Tanggal': datetime.now().strftime("%Y-%m-%d %H:%M"),
            'Pelanggan': 'Ibu Budi (Rumah 12)',
            'Menu': 'Paket Catering Rumahan',
            'Jumlah': 2,
            'Total Harga': 110000,
            'Status Bayar': 'Lunas'
        }
    ]

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "Halo! Selamat datang di layanan otomatis Katering Tante Uchi. 👩‍🍳✨\n\nKetik **'menu'** untuk melihat daftar hidangan hari ini atau ketik **'Pesan [Nama Menu] [Jumlah]'** untuk langsung order.\n*Contoh: Pesan Kuning 2 atau Pesan Rumahan 1*"}
    ]

# ===================================================================
# SIDEBAR / NAVIGASI SISTEM
# ===================================================================
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3448/3448077.png", width=80)
st.sidebar.title("Catering Tante Uchi v2")
st.sidebar.write("System: Smart Availability-Aware Chatbot & Digital Ledger")
st.sidebar.markdown("---")

pilihan_halaman = st.sidebar.radio(
    "Pilih Antarmuka / Role:",
    ["Dashboard Internal (Tante Uchi)", "Simulasi WhatsApp Chatbot (Pelanggan)"]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "💡 **Tips Demo:** Coba ubah stok menu menjadi 0 di halaman Dashboard, lalu beralih ke halaman Chatbot dan coba pesan menu tersebut. Lihat bagaimana AI mendeteksi status ketersediaannya secara real-time!"
)

# ===================================================================
# INTERFACES 1: DASHBOARD UTAMA TANTE UCHI
# ===================================================================
if pilihan_halaman == "Dashboard Internal (Tante Uchi)":
    st.title("👩‍🍳 Dashboard Pengelolaan Stok & Keuangan Digital")
    st.write("Halaman internal khusus untuk Tante Uchi memantau bisnis tanpa pusing rekap manual.")
    st.markdown("---")
    
    col1, col2 = st.columns([3, 2])
    
    with col1:
        st.subheader("📦 Monitoring Ketersediaan Produk (Real-time)")
        df_stok = pd.DataFrame.from_dict(st.session_state.menu_stok, orient='index')
        df_stok.index.name = 'Nama Menu/Makanan'
        df_stok = df_stok.reset_index()
        st.dataframe(df_stok.style.highlight_max(axis=0, subset=['stok']), use_container_width=True)
        
    with col2:
        st.subheader("✏️ Input Stok Sore Hari")
        st.write("Kelola data ketersediaan porsi makanan untuk jualan esok hari.")
        
        with st.form("form_update_stok", clear_on_submit=False):
            menu_terpilih = st.selectbox("Pilih Menu Makanan:", list(st.session_state.menu_stok.keys()))
            jumlah_stok_baru = st.number_input("Masukkan Jumlah Porsi Tersedia:", min_value=0, max_value=200, value=10)
            tombol_simpan = st.form_submit_button("Update Stok & Atur Otomatis")
            
            if tombol_simpan:
                st.session_state.menu_stok[menu_terpilih]['stok'] = jumlah_stok_baru
                if jumlah_stok_baru == 0:
                    st.session_state.menu_stok[menu_terpilih]['status'] = 'Habis'
                elif jumlah_stok_baru <= 3:
                    st.session_state.menu_stok[menu_terpilih]['status'] = 'Hampir Habis'
                else:
                    st.session_state.menu_stok[menu_terpilih]['status'] = 'Available'
                    
                st.success(f"Berhasil memperbarui {menu_terpilih}! Status otomatis disesuaikan.")
                st.rerun()

    st.markdown("---")
    st.subheader("💵 Modul Keuangan Digital (Digital Ledger)")
    st.write("Semua pesanan yang berhasil dikonfirmasi oleh chatbot akan otomatis tercatat di bawah ini.")
    
    if st.session_state.ledger_keuangan:
        df_ledger = pd.DataFrame(st.session_state.ledger_keuangan)
        
        total_omset_masuk = df_ledger['Total Harga'].sum()
        total_lunas = df_ledger[df_ledger['Status Bayar'] == 'Lunas']['Total Harga'].sum()
        total_piutang = df_ledger[df_ledger['Status Bayar'] == 'Belum Bayar']['Total Harga'].sum()
        
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Seluruh Pesanan (Omset)", f"Rp {total_omset_masuk:,}")
        m2.metric("Sudah Dibayar (Lunas)", f"Rp {total_lunas:,}", delta="Kas Masuk")
        m3.metric("Belum Dibayar (Tagihan)", f"Rp {total_piutang:,}", delta="- Perlu Ditagih", delta_color="inverse")
        
        st.write("### Detail Riwayat Transaksi")
        st.dataframe(df_ledger, use_container_width=True)
    else:
        st.info("Belum ada transaksi yang tercatat hari ini dari chatbot pelanggan.")

# ===================================================================
# INTERFACES 2: SIMULASI CHATBOT WHATSAPP PELANGGAN
# ===================================================================
elif pilihan_halaman == "Simulasi WhatsApp Chatbot (Pelanggan)":
    st.title("💬 WhatsApp AI Assistant - Catering Tante Uchi")
    st.write("Simulasi interaksi 24/7 antara Pelanggan Katering dengan sistem AI Chatbot.")
    st.markdown("---")
    
    for pesan in st.session_state.chat_history:
        with st.chat_message(pesan["role"]):
            st.markdown(pesan["content"])
            
    if input_user := st.chat_input("Ketik pesan Anda ke WhatsApp Katering..."):
        st.session_state.chat_history.append({"role": "user", "content": input_user})
        with st.chat_message("user"):
            st.markdown(input_user)
            
        input_bersih = input_user.lower().strip()
        respon_asisten = ""
        
        if "menu" in input_bersih or "hari ini" in input_bersih or "list" in input_bersih:
            respon_asisten = "📋 **DAFTAR MENU KATERING HARI INI:**\n\n"
            for nama_makanan, info in st.session_state.menu_stok.items():
                respon_asisten += f"• **{nama_makanan}**\n"
                respon_asisten += f"  Harga: Rp {info['harga']:,} / porsi\n"
                respon_asisten += f"  Status Ketersediaan: *{info['status']}* (Sisa stok: {info['stok']} porsi)\n\n"
            respon_asisten += "Silakan order dengan mengetik format: **Pesan [Nama Kata Kunci Menu] [Jumlah]**\n*Contoh: Pesan Kuning 2 atau Pesan Rumahan 1*"
            
        elif "pesan" in input_bersih or "order" in input_bersih:
            try:
                kata_kunci = input_bersih.split()
                menu_ditemukan = None
                
                # Logika pencarian fleksibel berdasarkan kata kunci teks menu
                for key_menu in st.session_state.menu_stok.keys():
                    # Memecah kata dari menu agar bisa dicocokkan secara parsial
                    kata_kata_menu = key_menu.lower().replace("(", "").replace(")", "").split()
                    for kata in kata_kata_menu:
                        if kata in input_bersih and kata not in ["box", "nasi", "nasbox"]:
                            menu_ditemukan = key_menu
                            break
                    if menu_ditemukan:
                        break
                
                porsi_dipesan = [int(s) for s in kata_kunci if s.isdigit()][0]
                
                if menu_ditemukan:
                    stok_saat_ini = st.session_state.menu_stok[menu_ditemukan]['stok']
                    
                    if stok_saat_ini >= porsi_dipesan:
                        st.session_state.menu_stok[menu_ditemukan]['stok'] -= porsi_dipesan
                        stok_terbaru = st.session_state.menu_stok[menu_ditemukan]['stok']
                        
                        if stok_terbaru == 0:
                            st.session_state.menu_stok[menu_ditemukan]['status'] = 'Habis'
                        elif stok_terbaru <= 3:
                            st.session_state.menu_stok[menu_ditemukan]['status'] = 'Hampir Habis'
                        
                        total_bayar = st.session_state.menu_stok[menu_ditemukan]['harga'] * porsi_dipesan
                        
                        st.session_state.ledger_keuangan.append({
                            'Tanggal': datetime.now().strftime("%Y-%m-%d %H:%M"),
                            'Pelanggan': 'Pelanggan WhatsApp (Demo)',
                            'Menu': menu_ditemukan,
                            'Jumlah': porsi_dipesan,
                            'Total Harga': total_bayar,
                            'Status Bayar': 'Belum Bayar'
                        })
                        
                        respon_asisten = f"✅ **PESANAN BERHASIL DIKONFIRMASI!**\n\nDetail Pesanan:\n- **Menu:** {menu_ditemukan}\n- **Jumlah:** {porsi_dipesan} porsi\n- **Total Biaya:** Rp {total_bayar:,}\n\n"
                        respon_asisten += "Pesanan Anda sudah masuk dalam sistem antrean masak Tante Uchi secara otomatis dan sisa stok telah kami amankan. Pengiriman maksimal jam 12:00 siang! 🚚"
                        
                    else:
                        respon_asisten = f"❌ **MAAF, STOK TIDAK MENCUKUPI**\n\nAnda ingin memesan **{porsi_dipesan} porsi {menu_ditemukan}**, tetapi sisa stok katering kami saat ini hanya tinggal **{stok_saat_ini} porsi**.\n\nApakah Anda berkenan mengurangi jumlah pesanan atau menggantinya dengan pilihan menu alternatif kami yang lain?"
                else:
                    respon_asisten = "⚠️ Menu katering tidak dikenali. Pastikan Anda menuliskan kata kunci menu dengan benar (Contoh: *Rumahan*, *Kuning*, *Daging*, *Ayam*, *Gomek*, *Liwet*, *Urap*, atau *Tumpeng*)."
            except Exception:
                respon_asisten = "🤖 Maaf, asisten katering kurang memahami format chat Anda. Mohon ketik pesanan dengan format baku, contoh: **Pesan Kuning 2**"
                
        elif "halo" in input_bersih or "pagi" in input_bersih or "siang" in input_bersih or "tanya" in input_bersih:
            respon_asisten = "Halo! Ada yang bisa asisten AI Tante Uchi bantu? Ketik **'menu'** untuk mengecek menu siap order hari ini ya!"
        else:
            respon_asisten = "🤖 Maaf, saya diprogram khusus untuk melayani pengecekan menu otomatis dan pemesanan katering. Silakan ketik kata kunci **'menu'** untuk memulai transaksi."
            
        st.session_state.chat_history.append({"role": "assistant", "content": respon_asisten})
        with st.chat_message("assistant"):
            st.markdown(respon_asisten)
            st.rerun()