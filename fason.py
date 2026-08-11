import datetime
import json
import urllib.request
import pandas as pd
import streamlit as st

# Sayfa Ayarları
st.set_page_config(
    page_title="SUVAY Fason Üretim ve Takip Merkezi", page_icon="🧵", layout="wide"
)

# --- TURSO BULUT VERİTABANI BAĞLANTI AYARLARI ---
URL = "https://suvay-db-vedatsuvay.aws-eu-west-1.turso.io/v2/pipeline"
TOKEN = "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJhIjoicnciLCJpYXQiOjE3ODY0Mzk0MjMsImlkIjoiMDE5ZmYwMTUtN2YwMS03NjkwLTk4NjgtZTFhOTdjNTAzYzVmIiwia2lkIjoiM1ZCS2tHRjlTQVU3MlhqSE9rNl96QTdOTFJoMXVCVWY4R19xZldsZV91dyIsInJpZCI6ImQ2YjkxMGNhLWRkNTYtNDc1OC1hNDc3LTNhNjIzZmI5ZTFjNiJ9.3Pwf88idS7gjUvko6tyrefbavpNWbwl4q8lcMrATTOBI2UjGRqtN8nC5vwsCxcZXm-Fj8OJhbZ31qHbkG6RZDQ"

class TursoDB:
    def execute(self, query, params=[]):
        formatted_params = []
        for p in params:
            if p is None:
                formatted_params.append({"type": "null"})
            elif isinstance(p, int):
                formatted_params.append({"type": "integer", "value": str(p)})
            elif isinstance(p, float):
                formatted_params.append({"type": "float", "value": p})
            else:
                formatted_params.append({"type": "text", "value": str(p)})
                
        payload = {"requests": [{"type": "execute", "stmt": {"sql": query, "args": formatted_params}}]}
        req = urllib.request.Request(URL, data=json.dumps(payload).encode('utf-8'), headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json"
        })
        try:
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read().decode('utf-8'))
        except Exception as e:
            st.error(f"Bulut bağlantı hatası: {e}")
            return None

def baglanti_kur():
    return TursoDB()

# SUVAY Kurumsal Renk Paleti ve Modern Arayüz CSS Entegrasyonu
st.markdown(
    """
    <style>
    .stApp {
        background-color: #f8fafc;
    }
    [data-testid="stSidebar"] {
        background-color: #0b192c;
        color: white !important;
    }
    [data-testid="stSidebar"] label p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] div {
        color: #f8fafc !important;
        font-weight: 500;
    }
    thead tr th {
        background-color: #0b192c !important;
        color: white !important;
    }
    .top-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background-color: #ffffff;
        padding: 12px 20px;
        border-radius: 10px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        margin-bottom: 25px;
    }
    [data-testid="stForm"] {
        background-color: #0b192c !important;
        padding: 25px !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 12px rgba(11, 25, 44, 0.15) !important;
    }
    [data-testid="stForm"] label p, [data-testid="stForm"] span {
        color: #f8fafc !important;
        font-weight: 600 !important;
    }
    div.stButton > button, div.stFormSubmitButton > button {
        background: linear-gradient(90deg, #ff7e5f 0%, #feb47b 100%) !important;
        color: white !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.6rem 1rem !important;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1) !important;
        width: 100% !important;
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        opacity: 0.9 !important;
    }
    .metric-card {
        background: linear-gradient(135deg, #0b192c 0%, #1e3a8a 100%);
        padding: 20px;
        border-radius: 12px;
        color: white;
        box-shadow: 0 4px 10px rgba(11, 25, 44, 0.2);
        text-align: center;
    }
    .metric-card h3 {
        margin: 0;
        font-size: 14px;
        color: #93c5fd;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-card h2 {
        margin: 8px 0 0 0;
        font-size: 28px;
        color: #ffffff;
        font-weight: 800;
    }
    </style>
""",
    unsafe_allow_html=True,
)

# --- VERİTABANI BAŞLANGIÇ TABLOLARI ---
def veritabani_hazirla():
    db = baglanti_kur()
    db.execute("CREATE TABLE IF NOT EXISTS fasoncular (isim TEXT PRIMARY KEY, telefon TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS urunler (stok_kodu TEXT PRIMARY KEY, aciklama TEXT)")
    db.execute("""
        CREATE TABLE IF NOT EXISTS parti_hareketleri (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fasoncu TEXT,
            stok_kodu TEXT,
            islem_tipi TEXT,
            tarih TEXT,
            adet INTEGER,
            irsaliye_no TEXT
        )
    """)

veritabani_hazirla()

def fasonculari_getir():
    db = baglanti_kur()
    res = db.execute("SELECT isim FROM fasoncular")
    try:
        rows = res["results"][0]["response"]["result"]["rows"]
        return [list(r[0].values())[0] for r in rows if r[0]]
    except Exception:
        return []

def fasoncu_detaylari_getir():
    db = baglanti_kur()
    res = db.execute("SELECT isim, telefon FROM fasoncular")
    try:
        rows = res["results"][0]["response"]["result"]["rows"]
        detaylar = {}
        for r in rows:
            isim = list(r[0].values())[0] if r[0] else ""
            tel = list(r[1].values())[0] if r[1] else ""
            if isim:
                detaylar[isim] = tel
        return detaylar
    except Exception:
        return {}

def urunleri_getir():
    db = baglanti_kur()
    res = db.execute("SELECT stok_kodu, aciklama FROM urunler")
    try:
        rows = res["results"][0]["response"]["result"]["rows"]
        urunler = {}
        for r in rows:
            kod = list(r[0].values())[0] if r[0] else ""
            aciklama = list(r[1].values())[0] if r[1] else ""
            if kod:
                urunler[kod] = aciklama
        return urunler
    except Exception:
        return {}

def hareketleri_getir():
    db = baglanti_kur()
    res = db.execute("SELECT id, fasoncu, stok_kodu, islem_tipi, tarih, adet, irsaliye_no FROM parti_hareketleri")
    try:
        result_block = res["results"][0]["response"]["result"]
        cols = [c["name"] for c in result_block["cols"]]
        rows = result_block["rows"]
        data = []
        for r in rows:
            row_data = {}
            for i, c in enumerate(cols):
                val = r[i]
                row_data[c] = list(val.values())[0] if val and list(val.values())[0] is not None else None
            data.append(row_data)
        return pd.DataFrame(data)
    except Exception:
        return pd.DataFrame(columns=["id", "fasoncu", "stok_kodu", "islem_tipi", "tarih", "adet", "irsaliye_no"])

def sonraki_irsaliye_no_uret():
    df = hareketleri_getir()
    son_id = int(df["id"].max()) if not df.empty and pd.notna(df["id"].max()) else 0
    return f"IRS-2026-{1001 + son_id}"

# --- SOL MENÜ ---
menu_secenekleri = [
    "📊 Ana Sayfa",
    "➕ Fasona Mal Bırak",
    "📥 Fasoncudan Mal Al",
    "📈 Raporlar & Excel",
    "🏭 Fasoncu Tanımlama",
    "📦 Ürün Tanımlama",
]

with st.sidebar:
    st.markdown(
        """
        <div style="text-align: center; padding: 10px 0;">
            <img src="https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSfGcLQo4cAcmiwUGtyy3k66ckuU7MtJL9bacoUEiDDbQ&s" width="110" style="border-radius: 8px; margin-bottom: 8px;">
            <h3 style="color: white; margin: 0; font-size: 18px; letter-spacing: 1px;">SUVAY</h3>
        </div>
    """,
        unsafe_allow_html=True,
    )
    st.markdown("---")
    secilen_menu = st.radio("Navigasyon", menu_secenekleri, label_visibility="collapsed")

    active_css = ""
    for idx, m_item in enumerate(menu_secenekleri):
        if secilen_menu == m_item:
            active_css += f"""
            div[data-testid="stSidebar"] div.row-widget.stRadio div:nth-child(1) div:nth-child({idx+1}) label {{
                background-color: #10b981 !important;
                border-radius: 8px;
                padding-left: 10px;
            }}
            div[data-testid="stSidebar"] div.row-widget.stRadio div:nth-child(1) div:nth-child({idx+1}) label p {{
                color: #ffffff !important;
                font-weight: 700 !important;
            }}
            """
        else:
            active_css += f"""
            div[data-testid="stSidebar"] div.row-widget.stRadio div:nth-child(1) div:nth-child({idx+1}) label p {{
                color: #cbd5e1 !important;
            }}
            """
    st.markdown(f"<style>{active_css}</style>", unsafe_allow_html=True)


def bakiye_hesapla():
    df = hareketleri_getir()
    if df.empty:
        return pd.DataFrame(
            columns=["Fasoncu", "Stok Kodu", "Ürün Açıklaması", "Üretimdeki Net Bakiye"]
        )

    aktif_fasoncular = fasonculari_getir()
    df = df[df["fasoncu"].isin(aktif_fasoncular)]

    if df.empty:
        return pd.DataFrame(
            columns=["Fasoncu", "Stok Kodu", "Ürün Açıklaması", "Üretimdeki Net Bakiye"]
        )

    df["Net_Adet"] = df.apply(
        lambda row: int(row["adet"])
        if "Sevk" in str(row["islem_tipi"])
        else -int(row["adet"]),
        axis=1,
    )
    bakiye_df = df.groupby(["fasoncu", "stok_kodu"])["Net_Adet"].sum().reset_index()
    bakiye_df = bakiye_df[bakiye_df["Net_Adet"] > 0]

    urunler_dict = urunleri_getir()
    bakiye_df["Ürün Açıklaması"] = bakiye_df["stok_kodu"].map(urunler_dict)
    bakiye_df = bakiye_df.rename(
        columns={
            "fasoncu": "FASONCU",
            "stok_kodu": "STOK KODU",
            "Net_Adet": "Üretimdeki Net Bakiye",
        }
    )
    return bakiye_df[
        ["FASONCU", "STOK KODU", "Ürün Açıklaması", "Üretimdeki Net Bakiye"]
    ]


def satir_renklendir(row):
    if "Sevk" in str(row["İŞLEM TİPİ"]):
        return ["background-color: #fef2f2; color: #991b1b"] * len(row)
    else:
        return ["background-color: #f0fdf4; color: #166534"] * len(row)


# ÜST BAR
st.markdown(
    """
    <div class="top-header">
        <div style="display: flex; align-items: center; gap: 8px; color: #64748b; font-size: 14px; font-weight: 500;">
            <span>🔍</span> <span>Dashboard / Fason Takip (Bulut)</span>
        </div>
        <div style="display: flex; align-items: center; gap: 15px;">
            <span style="font-weight: 600; color: #0b192c; font-size: 14px; padding-left: 10px;">👤 SUVAY</span>
        </div>
    </div>
""",
    unsafe_allow_html=True,
)


# --- 1. ANA SAYFA ---
if secilen_menu == "📊 Ana Sayfa":
    st.markdown(
        """
        <div style="margin-bottom: 20px;">
            <h1 style="color: #0b192c; font-size: 32px; font-weight: 800; margin-bottom: 5px;">SUVAY Fason Takip Programı</h1>
            <span style="font-size: 15px; font-style: italic; color: #475569; font-weight: 600;">✨ "Kalite kolay değil, kolay olsa herkes yapardı."</span>
        </div>
    """,
        unsafe_allow_html=True,
    )

    fasoncular = fasonculari_getir()
    urunler = urunleri_getir()
    bakiye_tablosu = bakiye_hesapla()

    toplam_fasoncu = len(fasoncular)
    toplam_urun = len(urunler)
    toplam_adet = (
        int(bakiye_tablosu["Üretimdeki Net Bakiye"].sum())
        if not bakiye_tablosu.empty
        else 0
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            f"""
            <div class="metric-card">
                <h3>Aktif Atölyeler</h3>
                <h2>{toplam_fasoncu}</h2>
            </div>
        """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="metric-card">
                <h3>Ürün Çeşitliliği</h3>
                <h2>{toplam_urun}</h2>
            </div>
        """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f"""
            <div class="metric-card">
                <h3>Toplam Üretim Yükü</h3>
                <h2>{toplam_adet} Adet</h2>
            </div>
        """,
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    if not bakiye_tablosu.empty:
        st.subheader("📈 Fasoncuların Üretim Yükü Dağılımı")
        grafik_df = (
            bakiye_tablosu.groupby("FASONCU")["Üretimdeki Net Bakiye"]
            .sum()
            .reset_index()
        )
        grafik_df = grafik_df.set_index("FASONCU")
        st.bar_chart(grafik_df, use_container_width=True)
        st.markdown("<br>", unsafe_allow_html=True)

    if not fasoncular:
        st.warning("Sistemde kayıtlı fasoncu bulunmuyor.")
    else:
        for i in range(0, len(fasoncular), 3):
            cols = st.columns(3)
            for j in range(3):
                if i + j < len(fasoncular):
                    fason = fasoncular[i + j]
                    fason_bakiyeleri = (
                        bakiye_tablosu[bakiye_tablosu["FASONCU"] == fason]
                        if not bakiye_tablosu.empty
                        else pd.DataFrame()
                    )

                    if not fason_bakiyeleri.empty:
                        fason_bakiyeleri = fason_bakiyeleri.sort_values(
                            by="Ürün Açıklaması", ascending=True
                        )

                    with cols[j]:
                        with st.container(border=True):
                            st.markdown(
                                f"### 🏭 {fason}", help=f"{fason} Atölyesi Üretim Detayları"
                            )
                            st.divider()

                            if fason_bakiyeleri.empty:
                                st.info("Aktif üretim kalemi yok.")
                                total_bakiye = 0
                            else:
                                total_bakiye = 0
                                for _, row in fason_bakiyeleri.iterrows():
                                    total_bakiye += row["Üretimdeki Net Bakiye"]
                                    aciklama = (
                                        row["Ürün Açıklaması"]
                                        if pd.notna(row["Ürün Açıklaması"])
                                        else ""
                                    )
                                    stık = row["STOK KODU"]
                                    adet = row["Üretimdeki Net Bakiye"]

                                    c_sol, c_sag = st.columns([3, 1])
                                    with c_sol:
                                        st.markdown(
                                            f"<div style='margin-bottom: -10px;'>📌 <b>{aciklama}</b>"
                                            f" <span style='color: #64748b; font-size:11px;'>({stık})</span></div>",
                                            unsafe_allow_html=True,
                                        )
                                    with c_sag:
                                        st.markdown(f"**{adet} ad**")
                                    st.markdown(
                                        "<hr style='margin: 8px 0; border: none; border-top: 1px"
                                        " solid #e2e8f0;'>",
                                        unsafe_allow_html=True,
                                    )

                            col_m1, col_m2 = st.columns([3, 1])
                            with col_m1:
                                st.markdown(
                                    "<h4 style='color: #10b981; margin:0;'>TOPLAM</h4>",
                                    unsafe_allow_html=True,
                                )
                            with col_m2:
                                st.markdown(
                                    f"<h4 style='color: #10b981; margin:0;'>{total_bakiye}</h4>",
                                    unsafe_allow_html=True,
                                )

    st.markdown("---")
    st.subheader("📜 Tüm Parti Hareketleri Geçmişi")
    tum_hareketler = hareketleri_getir()

    if not tum_hareketler.empty:
        tum_hareketler = tum_hareketler.sort_values(by="id", ascending=False)
        tum_hareketler["tarih"] = pd.to_datetime(
            tum_hareketler["tarih"], errors="coerce"
        ).dt.strftime("%d.%m.%Y")
        tum_hareketler = tum_hareketler.rename(
            columns={
                "id": "ID",
                "fasoncu": "FASONCU",
                "stok_kodu": "STOK KODU",
                "islem_tipi": "İŞLEM TİPİ",
                "tarih": "TARİH",
                "adet": "ADET",
                "irsaliye_no": "İRSALİYE NO",
            }
        )
        st.dataframe(
            tum_hareketler[
                [
                    "ID",
                    "FASONCU",
                    "STOK KODU",
                    "İŞLEM TİPİ",
                    "TARİH",
                    "ADET",
                    "İRSALİYE NO",
                ]
            ].style.apply(satir_renklendir, axis=1),
            use_container_width=True,
        )
    else:
        st.info("Henüz kayıtlı hareket bulunmuyor.")


# --- 2. FASONA MAL BIRAK ---
elif secilen_menu == "➕ Fasona Mal Bırak":
    st.header("Yeni Sevkiyat Oluştur: Fasona Çoklu Mal Bırak")
    fasoncular = fasonculari_getir()
    urunler = urunleri_getir()

    if not fasoncular or not urunler:
        st.warning("İşlem için önce Fasoncu ve Ürün tanımlamalısınız.")
    else:
        with st.form("sevk_formu"):
            col1, col2 = st.columns(2)
            with col1:
                fasoncu_sec = st.selectbox("Fasoncu Seç", fasoncular)
            with col2:
                irsaliye_no = st.text_input(
                    "İrsaliye No", value=sonraki_irsaliye_no_uret()
                )

            sevk_tarihi = st.date_input(
                "Sevk Tarihi", value=datetime.date.today()
            )

            st.markdown("---")
            st.markdown("#### 📦 Sevkedilecek Ürün Kalemleri")
            
            urun_secenekleri = [f"{kod} - {ad}" for kod, ad in urunler.items()]
            secilen_urunler_listesi = st.multiselect(
                "Bu İrsaliyede Yer Alacak Ürünleri Seçin", 
                urun_secenekleri
            )

            urun_adetleri = {}
            if secilen_urunler_listesi:
                st.markdown("Seçilen ürünlerin adetlerini giriniz:")
                for u_str in secilen_urunler_listesi:
                    urun_adetleri[u_str] = st.number_input(
                        f"{u_str} - Adet", min_value=1, value=100, step=1, key=f"adet_{u_str}"
                    )

            onay_butonu = st.form_submit_button(
                "Tüm Kalemleri Sevk Et ve Bakiyeleri Güncelle", type="primary"
            )

            if onay_butonu:
                if not secilen_urunler_listesi:
                    st.error("Lütfen en az bir ürün seçin!")
                else:
                    db = baglanti_kur()
                    eklenen_kalemler = []
                    for u_str in secilen_urunler_listesi:
                        stok_kodu = u_str.split(" - ")[0]
                        adet = urun_adetleri[u_str]
                        
                        db.execute(
                            "INSERT INTO parti_hareketleri (fasoncu, stok_kodu, islem_tipi, tarih, adet, irsaliye_no) VALUES (?, ?, ?, ?, ?, ?)",
                            [fasoncu_sec, stok_kodu, "Sevk (Bırakılan)", str(sevk_tarihi), int(adet), irsaliye_no],
                        )
                        eklenen_kalemler.append({"urun": u_str, "adet": adet})
                    
                    st.session_state["son_sevk"] = {
                        "fasoncu": fasoncu_sec,
                        "kalemler": eklenen_kalemler,
                        "irsaliye": irsaliye_no,
                        "tarih": sevk_tarihi.strftime("%d.%m.%Y"),
                    }
                    st.success(
                        f"İrsaliye ({irsaliye_no}): {fasoncu_sec} atölyesine toplu sevkiyat başarıyla kaydedildi!"
                    )

        if "son_sevk" in st.session_state:
            s_bilgi = st.session_state["son_sevk"]
            f_detaylar = fasoncu_detaylari_getir()
            tel = f_detaylar.get(s_bilgi["fasoncu"], "")

            st.markdown("---")
            st.markdown("### 💬 Tek Mesajla WhatsApp Bildirimi Gönder")
            
            kalemler_metin = ""
            for k in s_bilgi["kalemler"]:
                kalemler_metin += f"• *{k['adet']} Adet* - {k['urun']}\n"

            mesaj_metni = (
                f"Merhaba {s_bilgi['fasoncu']},\n\n"
                f"Yeni sevk edilen ürün bilgileriniz aşağıdadır:\n\n"
                f"📄 *İrsaliye No:* {s_bilgi['irsaliye']}\n"
                f"📅 *Sevk Tarihi:* {s_bilgi['tarih']}\n\n"
                f"*Sevk Edilen Ürünler:*\n"
                f"{kalemler_metin}\n"
                f"İyi çalışmalar dileriz.\n"
                f"*SUVAY*"
            )
            
            encoded_mesaj = urllib.parse.quote(mesaj_metni)

            if tel:
                temiz_tel = "".join(filter(str.isdigit, tel))
                if not temiz_tel.startswith("90") and len(temiz_tel) == 10:
                    temiz_tel = "90" + temiz_tel
                wa_url = f"https://wa.me/{temiz_tel}?text={encoded_mesaj}"
                st.link_button(
                    "📲 Tüm Ürünleri İçeren Tek WhatsApp Mesajını Gönder",
                    url=wa_url,
                    type="primary",
                )
            else:
                wa_web_url = f"https://wa.me/?text={encoded_mesaj}"
                st.warning(
                    f"⚠️ '{s_bilgi['fasoncu']}' için telefon numarası kayıtlı"
                    " değil."
                )
                st.link_button(
                    "📲 WhatsApp Web ile Paylaş",
                    url=wa_web_url,
                    type="primary",
                )


# --- 3. FASONDAN MAL AL ---
elif secilen_menu == "📥 Fasoncudan Mal Al":
    st.header("📥 Fasoncudan Üretilen Malları Toplu Teslim Alma")
    fasoncular = fasonculari_getir()
    if not fasoncular:
        st.warning("Kayıtlı fasoncu bulunmuyor.")
    else:
        with st.form("alim_formu"):
            fasoncu_sec = st.selectbox("Malı Teslim Aldığınız Fasoncu", fasoncular, key="alim_fason_sec")
            bakiye_df = bakiye_hesapla()
            fasoncu_bakiyeleri = bakiye_df[bakiye_df["FASONCU"] == fasoncu_sec]

            if fasoncu_bakiyeleri.empty:
                st.info("Bu fasoncuda şu an üretimde aktif ürün bulunmuyor.")
                st.form_submit_button("Mal Teslim Al", disabled=True)
            else:
                alim_tarihi = st.date_input(
                    "İşyerine Geliş Tarihi", value=datetime.date.today(), key="alim_tarih_giris"
                )
                
                st.markdown("---")
                st.markdown("#### 📥 Teslim Alınacak Ürünler ve Adetleri")
                
                urun_secenekleri = [
                    f"{row['STOK KODU']} - {row['Ürün Açıklaması']} (Bakiye: {row['Üretimdeki Net Bakiye']})"
                    for _, row in fasoncu_bakiyeleri.iterrows()
                ]
                
                secilen_alim_urunleri = st.multiselect(
                    "Depoya Teslim Alınan Ürünleri Seçin",
                    urun_secenekleri,
                    key="multiselect_alim_urun"
                )

                alim_adetleri = {}
                kalan_bakiyeler = {}
                if secilen_alim_urunleri:
                    for u_str in secilen_alim_urunleri:
                        max_bakiye = int(u_str.split("Bakiye: ")[1].replace(")", ""))
                        alinan_adet = st.number_input(
                            f"{u_str} - Alınan Adet", min_value=1, max_value=max_bakiye, value=max_bakiye, step=1, key=f"alim_adet_{u_str}"
                        )
                        alim_adetleri[u_str] = alinan_adet
                        kalan_bakiyeler[u_str] = max_bakiye - alinan_adet

                onay_alim = st.form_submit_button(
                    "Seçilen Ürünleri Teslim Al ve Bakiyelerden Düş", type="primary"
                )
                
                if onay_alim:
                    if not secilen_alim_urunleri:
                        st.error("Lütfen teslim alınan en az bir ürün seçin!")
                    else:
                        db = baglanti_kur()
                        alinan_kalemler = []
                        for u_str in secilen_alim_urunleri:
                            stok_kodu = u_str.split(" - ")[0]
                            adet = alim_adetleri[u_str]
                            kalan = kalan_bakiyeler[u_str]
                            
                            db.execute(
                                "INSERT INTO parti_hareketleri (fasoncu, stok_kodu, islem_tipi, tarih, adet, irsaliye_no) VALUES (?, ?, ?, ?, ?, ?)",
                                [fasoncu_sec, stok_kodu, "Alım (Teslim Alınan)", str(alim_tarihi), int(adet), "TESLİM-ALIM"],
                            )
                            alinan_kalemler.append({"urun": u_str, "adet": adet, "kalan": kalan})
                            
                        st.session_state["son_alim"] = {
                            "fasoncu": fasoncu_sec,
                            "kalemler": alinan_kalemler,
                            "tarih": alim_tarihi.strftime("%d.%m.%Y"),
                        }
                        st.success(
                            f"Başarıyla seçilen ürünler işyerine teslim alındı!"
                        )

        if "son_alim" in st.session_state:
            a_bilgi = st.session_state["son_alim"]
            f_detaylar = fasoncu_detaylari_getir()
            tel = f_detaylar.get(a_bilgi["fasoncu"], "")

            st.markdown("---")
            st.markdown("### 💬 Tek Mesajla Teslim Alındığına Dair Bilgi Gönder")
            
            kalemler_alim_metin = ""
            for k in a_bilgi["kalemler"]:
                temiz_urun_adi = k['urun'].split(" (Bakiye:")[0]
                kalemler_alim_metin += f"• *{k['adet']} Adet* - {temiz_urun_adi} (Kalan: {k['kalan']})\n"

            alim_mesaj = (
                f"Merhaba {a_bilgi['fasoncu']},\n\n"
                f"Atölyenizden teslim alınan ürün bilgileriniz aşağıdadır:\n\n"
                f"📅 *Teslim Alım Tarihi:* {a_bilgi['tarih']}\n\n"
                f"*Teslim Alınan Ürünler:*\n"
                f"{kalemler_alim_metin}\n"
                f"Teşekkür ederiz.\n"
                f"*SUVAY*"
            )
            
            encoded_alim_mesaj = urllib.parse.quote(alim_mesaj)

            if tel:
                temiz_tel = "".join(filter(str.isdigit, tel))
                if not temiz_tel.startswith("90") and len(temiz_tel) == 10:
                    temiz_tel = "90" + temiz_tel
                wa_url = f"https://wa.me/{temiz_tel}?text={encoded_alim_mesaj}"
                st.link_button(
                    "📲 Tüm Ürünleri İçeren Tek WhatsApp Mesajını Gönder",
                    url=wa_url,
                    type="primary",
                )
            else:
                wa_web_url = f"https://wa.me/?text={encoded_alim_mesaj}"
                st.link_button(
                    "📲 WhatsApp Web ile Teslimatı Paylaş",
                    url=wa_web_url,
                    type="primary",
                )


# --- 4. RAPORLAR & EXCEL ---
elif secilen_menu == "📈 Raporlar & Excel":
    st.header("📈 Tarih Aralığına Göre Üretim/Alım Raporu")
    st.markdown("Fasoncuların seçilen iki tarih aralığında atölyeniz adına teslim ettiği malların dökümünü raporlayın ve Excel olarak indirin.")

    tum_df = hareketleri_getir()
    if tum_df.empty:
        st.info("Henüz raporlanacak hareket verisi bulunmuyor.")
    else:
        alim_df = tum_df[tum_df["islem_tipi"].str.contains("Alım", na=False)].copy()
        
        if alim_df.empty:
            st.info("Kayıtlar arasında henüz fasoncudan teslim alınan (alım) hareketi yok.")
        else:
            col_t1, col_t2, col_t3 = st.columns(3)
            with col_t1:
                baslangic_tarihi = st.date_input("Başlangıç Tarihi", value=datetime.date.today().replace(day=1))
            with col_t2:
                bitis_tarihi = st.date_input("Bitiş Tarihi", value=datetime.date.today())
            with col_t3:
                fasoncu_filtre = st.selectbox("Fasoncu Filtrele", ["Tüm Fasoncular"] + fasonculari_getir())

            alim_df["tarih_dt"] = pd.to_datetime(alim_df["tarih"], errors="coerce").dt.date
            
            filtrelenmis_df = alim_df[
                (alim_df["tarih_dt"] >= baslangic_tarihi) & 
                (alim_df["tarih_dt"] <= bitis_tarihi)
            ]

            if fasoncu_filtre != "Tüm Fasoncular":
                filtrelenmis_df = filtrelenmis_df[filtrelenmis_df["fasoncu"] == fasoncu_filtre]

            if filtrelenmis_df.empty:
                st.warning("Seçilen tarih aralığında ve kriterde teslim alınan mal kaydı bulunamadı.")
            else:
                urunler_dict = urunleri_getir()
                filtrelenmis_df["Ürün Açıklaması"] = filtrelenmis_df["stok_kodu"].map(urunler_dict)
                filtrelenmis_df["tarih_tr"] = pd.to_datetime(filtrelenmis_df["tarih"], errors="coerce").dt.strftime("%d.%m.%Y")

                rapor_gosterim = filtrelenmis_df[["fasoncu", "stok_kodu", "Ürün Açıklaması", "adet", "tarih_tr", "irsaliye_no"]].copy()
                rapor_gosterim.columns = ["Fasoncu", "Stok Kodu", "Ürün Açıklaması", "Teslim Alınan Adet", "Tarih", "İşlem Notu"]
                
                st.markdown("### 📋 Rapor Önizlemesi")
                st.dataframe(rapor_gosterim, use_container_width=True)

                toplam_teslim_adet = rapor_gosterim["Teslim Alınan Adet"].astype(int).sum()
                st.success(f"Seçilen aralıkta toplam **{toplam_teslim_adet} adet** ürün teslim alınmıştır.")

                import io
                output = io.BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    rapor_gosterim.to_excel(writer, index=False, sheet_name='Fason_Teslimat_Raporu')
                excel_data = output.getvalue()

                bas_str_file = baslangic_tarihi.strftime("%d-%m-%Y")
                bit_str_file = bitis_tarihi.strftime("%d-%m-%Y")

                st.download_button(
                    label="📥 Excel Raporunu İndir (.xlsx)",
                    data=excel_data,
                    file_name=f"SUVAY_Fason_Raporu_{bas_str_file}_{bit_str_file}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary"
                )


# --- 5. FASONCU TANIMLAMA ---
elif secilen_menu == "🏭 Fasoncu Tanımlama":
    st.header("🏭 Fason Atölye Yönetimi")
    with st.form("fasoncu_form"):
        yeni_fasoncu = st.text_input("Yeni Fasoncu / Atölye Adı")
        fasoncu_tel = st.text_input("Telefon Numarası (Örn: 5551234567)")
        if st.form_submit_button("Fasoncuyu Kaydet"):
            if yeni_fasoncu:
                db = baglanti_kur()
                res = db.execute("INSERT INTO fasoncular (isim, telefon) VALUES (?, ?)", [yeni_fasoncu, fasoncu_tel])
                if res and "error" in res:
                    st.warning("Bu fasoncu zaten kayıtlı veya bir hata oluştu!")
                else:
                    st.success(f"'{yeni_fasoncu}' başarıyla buluta eklendi!")
                    st.rerun()
            else:
                st.warning("Lütfen geçerli bir isim girin.")

    st.markdown("### Kayıtlı Fasoncular")
    fason_detaylar = fasoncu_detaylari_getir()
    for f, tel in fason_detaylar.items():
        col_a, col_b, col_c, col_d = st.columns([2, 2, 1, 1])
        col_a.write(f"✔️ **{f}**")
        col_b.write(f"📞 {tel if tel else 'Telefon Yok'}")
        
        if col_c.button("Düzelt", key=f"edit_f_{f}"):
            st.session_state[f"duzenle_fason_{f}"] = True
            
        if col_d.button("Sil", key=f"del_f_{f}"):
            db = baglanti_kur()
            db.execute("DELETE FROM fasoncular WHERE isim = ?", [f])
            st.rerun()
            
        if st.session_state.get(f"duzenle_fason_{f}", False):
            with st.form(key=f"form_edit_f_{f}"):
                yeni_isim = st.text_input("Yeni Atölye Adı", value=f)
                yeni_tel = st.text_input("Yeni Telefon Numarası", value=tel if tel else "")
                if st.form_submit_button("Güncellemeyi Kaydet"):
                    if yeni_isim:
                        db = baglanti_kur()
                        db.execute("UPDATE fasoncular SET isim = ?, telefon = ? WHERE isim = ?", [yeni_isim, yeni_tel, f])
                        db.execute("UPDATE parti_hareketleri SET fasoncu = ? WHERE fasoncu = ?", [yeni_isim, f])
                        st.session_state[f"duzenle_fason_{f}"] = False
                        st.success("Atölye bilgileri başarıyla güncellendi!")
                        st.rerun()
                    else:
                        st.session_state[f"duzenle_fason_{f}"] = False
                        st.rerun()


# --- 6. ÜRÜN TANIMLAMA ---
elif secilen_menu == "📦 Ürün Tanımlama":
    st.header("📦 Stok Kodlu Ürün Yönetimi")
    with st.form("urun_form"):
        stok_kodu = st.text_input("Stok Kodu (Örn: KDN-ELB-B)")
        urun_aciklama = st.text_input("Ürün Açıklaması")
        if st.form_submit_button("Ürünü Kaydet"):
            if stok_kodu and urun_aciklama:
                db = baglanti_kur()
                res = db.execute("INSERT INTO urunler (stok_kodu, aciklama) VALUES (?, ?)", [stok_kodu, urun_aciklama])
                if res and "error" in res:
                    st.warning("Bu stok kodu zaten bulutta kayıtlı!")
                else:
                    st.success(f"'{stok_kodu}' başarıyla kaydedildi!")
                    st.rerun()
            else:
                st.warning("Tüm alanları doldurun.")

    st.markdown("### Kayıtlı Ürünler")
    for kod, aciklama in urunleri_getir().items():
        col1, col2, col3 = st.columns([3, 1, 1])
        col1.write(f"📌 **{kod}** ➔ {aciklama}")
        
        if col2.button("Düzelt", key=f"edit_u_{kod}"):
            st.session_state[f"duzenle_urun_{kod}"] = True
            
        if col3.button("Sil", key=f"del_u_{kod}"):
            db = baglanti_kur()
            db.execute("DELETE FROM urunler WHERE stok_kodu = ?", [kod])
            st.rerun()
            
        if st.session_state.get(f"duzenle_urun_{kod}", False):
            with st.form(key=f"form_edit_u_{kod}"):
                yeni_aciklama = st.text_input("Yeni Ürün Açıklaması", value=aciklama)
                if st.form_submit_button("Ürünü Güncelle"):
                    if yeni_aciklama:
                        db = baglanti_kur()
                        db.execute("UPDATE urunler SET aciklama = ? WHERE stok_kodu = ?", [yeni_aciklama, kod])
                        st.session_state[f"duzenle_urun_{kod}"] = False
                        st.success("Ürün açıklaması başarıyla güncellendi!")
                        st.rerun()