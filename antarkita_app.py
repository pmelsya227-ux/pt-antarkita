import streamlit as st
import pandas as pd
from datetime import date, datetime
from io import BytesIO

# ==========================================================
# PT ANTARKITA - Aplikasi Administrasi Jasa Pengiriman
# Demo akademik: data tersimpan di session selama aplikasi aktif.
# ==========================================================

st.set_page_config(
    page_title="PT AntarKita | Admin",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- KONFIGURASI ----------
MODAL_AWAL_DEFAULT = 5_000_000
TARGET_HARIAN_DEFAULT = 30

DEFAULT_SERVICES = {
    "Reguler": {"tarif": 10000, "biaya": 4000, "estimasi": "2–3 hari"},
    "Express": {"tarif": 15000, "biaya": 6000, "estimasi": "1 hari"},
    "Same Day": {"tarif": 20000, "biaya": 9000, "estimasi": "Hari yang sama"},
}

# ---------- SESSION STATE ----------
if "shipments" not in st.session_state:
    st.session_state.shipments = []
if "expenses" not in st.session_state:
    st.session_state.expenses = []
if "services" not in st.session_state:
    st.session_state.services = DEFAULT_SERVICES.copy()
if "modal_awal" not in st.session_state:
    st.session_state.modal_awal = MODAL_AWAL_DEFAULT
if "target_harian" not in st.session_state:
    st.session_state.target_harian = TARGET_HARIAN_DEFAULT
if "last_resi_number" not in st.session_state:
    st.session_state.last_resi_number = 0

# ---------- STYLE ----------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background: #F4F7FB; }
    section[data-testid="stSidebar"] { background: #102B46; }
    section[data-testid="stSidebar"] * { color: #F4F8FC !important; }
    .brand { font-size: 25px; font-weight: 800; color: #FFFFFF; letter-spacing: .2px; }
    .brand-sub { color: #B9D1E3; font-size: 11px; letter-spacing: 1.5px; }
    .page-kicker { color: #1685B7; font-size: 12px; font-weight: 700; letter-spacing: 1.4px; }
    .page-title { color: #153653; font-size: 30px; font-weight: 800; margin: 0 0 4px 0; }
    .page-desc { color: #64748B; font-size: 14px; margin-bottom: 22px; }
    div[data-testid="stMetric"] {
        background: #FFFFFF; border: 1px solid #E4EAF1;
        padding: 17px 18px; border-radius: 14px;
        box-shadow: 0 3px 12px rgba(16,43,70,.04);
    }
    div[data-testid="stMetricLabel"] p { color: #64748B !important; font-size: 13px; }
    div[data-testid="stMetricValue"] { color: #153653; font-weight: 800; }
    .info-box {
        background: #FFFFFF; border: 1px solid #E4EAF1; border-radius: 14px;
        padding: 18px 20px; margin-bottom: 12px;
    }
    .small-muted { color: #64748B; font-size: 12px; }
    div.stButton > button[kind="primary"] {
        background: #087EAA; border: 0; border-radius: 9px; font-weight: 600;
    }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ---------- FUNGSI BANTU ----------
def rupiah(value):
    return "Rp" + f"{int(value):,}".replace(",", ".")

def next_resi():
    st.session_state.last_resi_number += 1
    return f"AK-{date.today():%y%m%d}-{st.session_state.last_resi_number:04d}"

def shipment_dataframe(items=None):
    items = st.session_state.shipments if items is None else items
    columns = ["No. Resi", "Tanggal", "Pelanggan", "No. HP", "Tujuan",
               "Layanan", "Jumlah Paket", "Tarif", "Pendapatan",
               "Biaya Operasional", "Status"]
    if not items:
        return pd.DataFrame(columns=columns)
    return pd.DataFrame(items)[columns]

def expense_dataframe(items=None):
    items = st.session_state.expenses if items is None else items
    columns = ["Tanggal", "Kategori", "Keterangan", "Nominal"]
    if not items:
        return pd.DataFrame(columns=columns)
    return pd.DataFrame(items)[columns]

def money_total(data, key):
    return sum(int(row.get(key, 0)) for row in data)

def page_header(kicker, title, description):
    st.markdown(f'<div class="page-kicker">{kicker}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-desc">{description}</div>', unsafe_allow_html=True)

def get_report_data(start_date, end_date):
    shipments = [
        x for x in st.session_state.shipments
        if start_date <= x["Tanggal"] <= end_date
    ]
    expenses = [
        x for x in st.session_state.expenses
        if start_date <= x["Tanggal"] <= end_date
    ]
    revenue = money_total(shipments, "Pendapatan")
    shipping_cost = money_total(shipments, "Biaya Operasional")
    extra_cost = money_total(expenses, "Nominal")
    total_cost = shipping_cost + extra_cost
    profit = revenue - total_cost
    packages = sum(int(x["Jumlah Paket"]) for x in shipments)
    return shipments, expenses, revenue, shipping_cost, extra_cost, total_cost, profit, packages

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown('<div class="brand">📦 AntarKita</div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-sub">ADMINISTRATOR PANEL</div>', unsafe_allow_html=True)
    st.markdown("---")
    menu = st.radio(
        "NAVIGASI",
        ["Dashboard", "Input Pengiriman", "Data Pengiriman",
         "Layanan & Tarif", "Pengeluaran", "Laporan Keuangan", "Pengaturan"],
        label_visibility="visible"
    )
    st.markdown("---")
    st.caption("PT ANTARKITA")
    st.caption("Antar Cepat, Sampai Tepat")
    st.caption("Demo aplikasi untuk tugas Pengantar Coding")

# ---------- DASHBOARD ----------
if menu == "Dashboard":
    page_header("RINGKASAN OPERASIONAL", "Dashboard", "Pantau aktivitas pengiriman dan kondisi keuangan perusahaan.")
    today = date.today()
    today_shipments = [x for x in st.session_state.shipments if x["Tanggal"] == today]
    today_expenses = [x for x in st.session_state.expenses if x["Tanggal"] == today]
    packages = sum(x["Jumlah Paket"] for x in today_shipments)
    revenue = money_total(today_shipments, "Pendapatan")
    shipping_cost = money_total(today_shipments, "Biaya Operasional")
    other_cost = money_total(today_expenses, "Nominal")
    profit = revenue - shipping_cost - other_cost
    target = st.session_state.target_harian
    progress = min(packages / target, 1.0) if target > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Paket hari ini", f"{packages} paket", f"Target {target} paket")
    c2.metric("Pendapatan hari ini", rupiah(revenue))
    c3.metric("Pengeluaran hari ini", rupiah(shipping_cost + other_cost))
    c4.metric("Laba / rugi hari ini", rupiah(profit))

    st.markdown("### Pencapaian target pengiriman")
    st.progress(progress)
    st.caption(f"{packages} dari {target} paket · {max(target-packages, 0)} paket lagi untuk mencapai target.")
    if packages >= target:
        st.success("Target pengiriman harian tercapai.")
    else:
        st.info("Target pengiriman harian belum tercapai.")

    left, right = st.columns([1.2, 1])
    with left:
        st.markdown("### Transaksi terbaru")
        recent = sorted(st.session_state.shipments, key=lambda x: (x["Tanggal"], x["No. Resi"]), reverse=True)[:5]
        if recent:
            st.dataframe(shipment_dataframe(recent), use_container_width=True, hide_index=True)
        else:
            st.info("Belum ada transaksi. Tambahkan pengiriman melalui menu Input Pengiriman.")
    with right:
        st.markdown("### Ringkasan perusahaan")
        st.markdown(f"""
        <div class="info-box">
            <div class="small-muted">Modal awal simulasi</div>
            <h2 style="color:#153653;margin:4px 0 12px 0;">{rupiah(st.session_state.modal_awal)}</h2>
            <div class="small-muted">Jenis layanan aktif</div>
            <h3 style="color:#153653;margin:4px 0;">{len(st.session_state.services)} layanan</h3>
            <div class="small-muted">Total transaksi tersimpan</div>
            <h3 style="color:#153653;margin:4px 0;">{len(st.session_state.shipments)} transaksi</h3>
        </div>
        """, unsafe_allow_html=True)

# ---------- INPUT PENGIRIMAN ----------
elif menu == "Input Pengiriman":
    page_header("TRANSAKSI BARU", "Input Pengiriman", "Masukkan informasi pelanggan dan paket untuk mencatat transaksi.")
    with st.form("shipment_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            customer = st.text_input("Nama pelanggan *", placeholder="Contoh: Andi Saputra")
            phone = st.text_input("Nomor HP", placeholder="Contoh: 081234567890")
            destination = st.text_input("Kota / tujuan pengiriman *", placeholder="Contoh: Padang")
        with col2:
            shipment_date = st.date_input("Tanggal transaksi", value=date.today())
            service_names = list(st.session_state.services.keys())
            service_name = st.selectbox("Jenis layanan", service_names)
            quantity = st.number_input("Jumlah paket", min_value=1, max_value=1000, value=1, step=1)
        submitted = st.form_submit_button("＋ Simpan Pengiriman", type="primary", use_container_width=True)

    if submitted:
        if not customer.strip() or not destination.strip():
            st.error("Nama pelanggan dan tujuan wajib diisi.")
        else:
            service = st.session_state.services[service_name]
            tariff = int(service["tarif"])
            cost = int(service["biaya"])
            st.session_state.shipments.append({
                "No. Resi": next_resi(),
                "Tanggal": shipment_date,
                "Pelanggan": customer.strip(),
                "No. HP": phone.strip(),
                "Tujuan": destination.strip(),
                "Layanan": service_name,
                "Jumlah Paket": int(quantity),
                "Tarif": tariff,
                "Pendapatan": tariff * int(quantity),
                "Biaya Operasional": cost * int(quantity),
                "Status": "Diproses"
            })
            st.success("Transaksi pengiriman berhasil disimpan.")

    st.markdown("### Tarif layanan")
    service_cards = st.columns(max(1, len(st.session_state.services)))
    for idx, (name, data) in enumerate(st.session_state.services.items()):
        with service_cards[idx]:
            st.metric(name, rupiah(data["tarif"]))
            st.caption(f"Estimasi: {data['estimasi']}")

# ---------- DATA PENGIRIMAN ----------
elif menu == "Data Pengiriman":
    page_header("MANAJEMEN PAKET", "Data Pengiriman", "Cari, periksa, dan perbarui status paket yang tercatat.")
    if st.session_state.shipments:
        df = shipment_dataframe()
        search = st.text_input("Cari resi, pelanggan, atau tujuan")
        if search:
            mask = df.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
            df = df[mask]
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("### Perbarui status pengiriman")
        resi_list = [x["No. Resi"] for x in st.session_state.shipments]
        selected_resi = st.selectbox("Pilih nomor resi", resi_list)
        status_options = ["Diproses", "Dalam Perjalanan", "Terkirim", "Dibatalkan"]
        current = next(x["Status"] for x in st.session_state.shipments if x["No. Resi"] == selected_resi)
        new_status = st.selectbox("Status baru", status_options, index=status_options.index(current))
        if st.button("Simpan Status", type="primary"):
            for item in st.session_state.shipments:
                if item["No. Resi"] == selected_resi:
                    item["Status"] = new_status
                    break
            st.success(f"Status {selected_resi} diperbarui menjadi {new_status}.")
            st.rerun()

        csv = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇ Unduh data pengiriman (CSV)", csv, "data_pengiriman_antarkita.csv", "text/csv")
    else:
        st.info("Belum ada data pengiriman. Silakan tambahkan transaksi terlebih dahulu.")

# ---------- LAYANAN ----------
elif menu == "Layanan & Tarif":
    page_header("KATALOG PERUSAHAAN", "Layanan & Tarif", "Daftar layanan, tarif pelanggan, dan biaya operasional per paket.")
    rows = []
    for name, data in st.session_state.services.items():
        rows.append({
            "Layanan": name,
            "Tarif": rupiah(data["tarif"]),
            "Biaya operasional": rupiah(data["biaya"]),
            "Estimasi": data["estimasi"],
            "Margin per paket": rupiah(data["tarif"] - data["biaya"])
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.caption("Tarif dan biaya di atas adalah asumsi simulasi untuk tugas, bukan tarif jasa ekspedisi sebenarnya.")

    st.markdown("### Tambah layanan")
    with st.form("service_form"):
        new_name = st.text_input("Nama layanan", placeholder="Contoh: Cargo")
        a, b = st.columns(2)
        new_tariff = a.number_input("Tarif per paket (Rp)", min_value=1, value=25000, step=1000)
        new_cost = b.number_input("Biaya operasional per paket (Rp)", min_value=0, value=12000, step=1000)
        new_eta = st.text_input("Estimasi pengiriman", value="2–4 hari")
        add_service = st.form_submit_button("Tambah layanan")
    if add_service:
        if not new_name.strip():
            st.error("Nama layanan harus diisi.")
        elif new_name.strip() in st.session_state.services:
            st.error("Nama layanan sudah tersedia.")
        elif new_cost > new_tariff:
            st.warning("Biaya operasional lebih besar daripada tarif. Pastikan angka sudah benar.")
        else:
            st.session_state.services[new_name.strip()] = {
                "tarif": int(new_tariff), "biaya": int(new_cost), "estimasi": new_eta
            }
            st.success("Layanan berhasil ditambahkan.")
            st.rerun()

# ---------- PENGELUARAN ----------
elif menu == "Pengeluaran":
    page_header("PENCATATAN BIAYA", "Pengeluaran Operasional", "Catat biaya tambahan perusahaan di luar biaya operasional per paket.")
    with st.form("expense_form", clear_on_submit=True):
        exp_date = st.date_input("Tanggal pengeluaran", value=date.today())
        category = st.selectbox("Kategori", ["Bahan bakar", "Gaji", "Perawatan kendaraan", "Perlengkapan", "Internet/komunikasi", "Lainnya"])
        description = st.text_input("Keterangan", placeholder="Contoh: Bensin kurir")
        amount = st.number_input("Nominal pengeluaran (Rp)", min_value=1, value=50000, step=5000)
        save_expense = st.form_submit_button("＋ Simpan Pengeluaran", type="primary")
    if save_expense:
        if not description.strip():
            st.error("Keterangan pengeluaran harus diisi.")
        else:
            st.session_state.expenses.append({
                "Tanggal": exp_date, "Kategori": category,
                "Keterangan": description.strip(), "Nominal": int(amount)
            })
            st.success("Pengeluaran berhasil dicatat.")

    st.markdown("### Riwayat pengeluaran")
    if st.session_state.expenses:
        st.dataframe(expense_dataframe(), use_container_width=True, hide_index=True)
        csv = expense_dataframe().to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇ Unduh pengeluaran (CSV)", csv, "pengeluaran_antarkita.csv", "text/csv")
    else:
        st.info("Belum ada pengeluaran tambahan.")

# ---------- LAPORAN KEUANGAN ----------
elif menu == "Laporan Keuangan":
    page_header("ANALISIS KEUANGAN", "Laporan Keuangan", "Hitung pendapatan, biaya, dan laba/rugi berdasarkan periode yang dipilih.")
    c1, c2 = st.columns(2)
    start_date = c1.date_input("Dari tanggal", value=date.today(), key="report_start")
    end_date = c2.date_input("Sampai tanggal", value=date.today(), key="report_end")

    if start_date > end_date:
        st.error("Tanggal awal tidak boleh melewati tanggal akhir.")
    else:
        shipments, expenses, revenue, ship_cost, extra_cost, total_cost, profit, packages = get_report_data(start_date, end_date)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total paket", f"{packages} paket")
        m2.metric("Pendapatan", rupiah(revenue))
        m3.metric("Total biaya", rupiah(total_cost))
        m4.metric("Laba / rugi", rupiah(profit))

        st.markdown("### Rincian perhitungan")
        detail = pd.DataFrame([
            {"Komponen": "Pendapatan pengiriman", "Nominal": revenue},
            {"Komponen": "Biaya operasional per paket", "Nominal": ship_cost},
            {"Komponen": "Pengeluaran tambahan", "Nominal": extra_cost},
            {"Komponen": "Total biaya", "Nominal": total_cost},
            {"Komponen": "Laba / rugi bersih", "Nominal": profit},
        ])
        detail["Nominal"] = detail["Nominal"].apply(rupiah)
        st.dataframe(detail, use_container_width=True, hide_index=True)

        if profit > 0:
            st.success("Perusahaan memperoleh laba pada periode ini.")
        elif profit < 0:
            st.error("Perusahaan mengalami kerugian pada periode ini.")
        else:
            st.info("Pendapatan dan biaya seimbang (impas) pada periode ini.")

        st.markdown("### Rincian transaksi pada periode")
        if shipments:
            st.dataframe(shipment_dataframe(shipments), use_container_width=True, hide_index=True)
        else:
            st.info("Tidak ada transaksi pengiriman pada periode ini.")
        st.markdown("### Rincian pengeluaran tambahan")
        if expenses:
            st.dataframe(expense_dataframe(expenses), use_container_width=True, hide_index=True)
        else:
            st.info("Tidak ada pengeluaran tambahan pada periode ini.")

        report_csv = pd.DataFrame([
            {"Komponen": "Periode", "Nominal": f"{start_date} s.d. {end_date}"},
            {"Komponen": "Total paket", "Nominal": packages},
            {"Komponen": "Pendapatan", "Nominal": revenue},
            {"Komponen": "Biaya operasional paket", "Nominal": ship_cost},
            {"Komponen": "Pengeluaran tambahan", "Nominal": extra_cost},
            {"Komponen": "Total biaya", "Nominal": total_cost},
            {"Komponen": "Laba/rugi", "Nominal": profit},
        ]).to_csv(index=False).encode("utf-8-sig")
        st.download_button("⬇ Unduh ringkasan laporan (CSV)", report_csv, "laporan_keuangan_antarkita.csv", "text/csv")

# ---------- PENGATURAN ----------
elif menu == "Pengaturan":
    page_header("KONFIGURASI SISTEM", "Pengaturan Perusahaan", "Atur modal awal simulasi dan target pengiriman harian.")
    with st.form("settings_form"):
        capital = st.number_input("Modal awal perusahaan (Rp)", min_value=0, value=int(st.session_state.modal_awal), step=100000)
        target = st.number_input("Target paket per hari", min_value=1, value=int(st.session_state.target_harian), step=1)
        save_settings = st.form_submit_button("Simpan Pengaturan", type="primary")
    if save_settings:
        st.session_state.modal_awal = int(capital)
        st.session_state.target_harian = int(target)
        st.success("Pengaturan berhasil disimpan.")

    st.markdown("### Informasi penting")
    st.warning(
        "Aplikasi ini merupakan simulasi akademik. Data disimpan sementara di memori sesi Streamlit. "
        "Jika aplikasi dimulai ulang atau sesi terputus, data dapat hilang. Unduh CSV secara berkala untuk menyimpan salinan."
    )
    if st.button("Hapus seluruh data transaksi dan pengeluaran", type="secondary"):
        st.session_state.shipments = []
        st.session_state.expenses = []
        st.session_state.last_resi_number = 0
        st.success("Data transaksi dan pengeluaran telah dikosongkan.")
        st.rerun()

# ---------- FOOTER ----------
st.markdown("---")
st.markdown(
    '<div style="text-align:center;color:#94A3B8;font-size:11px;">'
    '© PT AntarKita · Antar Cepat, Sampai Tepat · Aplikasi simulasi Pengantar Coding'
    '</div>',
    unsafe_allow_html=True
)
# ---------- BACKUP & RESTORE DATA (CSV) ----------
st.sidebar.markdown("---")
with st.sidebar.expander("💾 Simpan / Muat Data (CSV)"):
    # 1. Unduh Data Pengiriman
    df_ship = shipment_dataframe()
    if not df_ship.empty:
        csv_ship = df_ship.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Unduh Data Pengiriman",
            data=csv_ship,
            file_name="data_pengiriman_antarkita.csv",
            mime="text/csv",
            use_container_width=True
        )
    else:
        st.caption("Belum ada data pengiriman.")

    # 2. Unggah Data Pengiriman
    up_ship = st.file_uploader("📤 Unggah CSV Pengiriman", type=["csv"], key="up_ship")
    if up_ship is not None:
        df_loaded = pd.read_csv(up_ship)
        # Ubah kolom Tanggal kembali ke format date Python agar tidak error di Dashboard
        df_loaded["Tanggal"] = pd.to_datetime(df_loaded["Tanggal"]).dt.date
        st.session_state.shipments = df_loaded.to_dict(orient="records")
        st.success("Data pengiriman dipulihkan!")
        st.rerun()
