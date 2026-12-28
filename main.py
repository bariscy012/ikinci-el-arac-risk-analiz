
import streamlit as st
from pathlib import Path

from database import (
    arac_ekle,
    araclari_getir,
    arac_sil,
    ekspertiz_ekle,
    ekspertizleri_getir,
    bakim_ekle,
    bakimlari_getir
)

from analysis import risk_puani_hesapla
from price_analysis import fiyat_karsilastir
from market_analysis import piyasa_analizi_yap
from recommendations import araclari_sirala
from cost_analysis import toplam_maliyet_hesapla
from explanations import arac_onerisi_acikla
from report import pdf_raporu_olustur


# ==================================================
# SAYFA AYARLARI
# ==================================================

st.set_page_config(
    page_title="İkinci El Araç Risk Analiz Sistemi",
    page_icon="🚗",
    layout="wide"
)


# ==================================================
# TASARIM VE CSS
# ==================================================

st.markdown("""
<style>

/* Genel kart tasarımı */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE5EF !important;
    border-radius: 12px !important;
    padding: 12px !important;
    box-shadow: 0 3px 10px rgba(20, 45, 78, 0.06);
}

/* Bölüm başlıkları */
h2 {
    border-bottom: 2px solid #DCE5EF;
    padding-bottom: 8px;
}

/* Giriş alanları */
.stTextInput input,
.stNumberInput input {
    border-radius: 7px !important;
}

/* Seçim kutuları */
.stSelectbox [data-baseweb="select"] {
    border-radius: 7px !important;
}

/* Ana sayfa arka planı */
.stApp,
[data-testid="stAppViewContainer"] {
    background-color: #F4F7FB !important;
}

/* İçerik alanı */
[data-testid="stMain"] {
    background-color: #F4F7FB !important;
}

/* Başlıklar */
h1, h2, h3 {
    color: #142D4E !important;
}

/* Butonlar */
.stButton > button {
    background-color: #142D4E !important;
    color: white !important;
    border-radius: 8px;
    border: none;
    padding: 10px 20px;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #2471A3 !important;
}

/* Bilgi kartları */
div[data-testid="stMetric"] {
    background-color: white !important;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #DCE5EF;
}

/* Ayırıcılar */
hr {
    border-color: #DCE5EF;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# ANA BAŞLIK
# ==================================================

st.title("🚗 İkinci El Araç Risk Analiz Sistemi")
st.write("Araç kayıt, risk değerlendirme ve piyasa analiz paneli")


# ==================================================
# YENİ ARAÇ EKLEME
# ==================================================

st.header("Yeni Araç Ekle")

with st.form("arac_ekleme_formu"):

    col1, col2 = st.columns(2)

    with col1:
        marka = st.text_input("Marka")
        model = st.text_input("Model")

        yil = st.number_input(
            "Model Yılı",
            min_value=1980,
            max_value=2026,
            value=2020
        )

        kilometre = st.number_input(
            "Kilometre",
            min_value=0,
            value=50000
        )

    with col2:
        yakit_turu = st.selectbox(
            "Yakıt Türü",
            ["Benzin", "Dizel", "LPG", "Hibrit", "Elektrik"]
        )

        vites_turu = st.selectbox(
            "Vites Türü",
            ["Manuel", "Otomatik", "Yarı Otomatik"]
        )

        motor_hacmi = st.number_input(
            "Motor Hacmi (Litre)",
            min_value=0.0,
            max_value=10.0,
            value=1.6,
            step=0.1
        )

        fiyat = st.number_input(
            "İlan Fiyatı (TL)",
            min_value=0.0,
            value=1000000.0,
            step=10000.0
        )

    aciklama = st.text_area("Araç Açıklaması")

    gonder = st.form_submit_button("Aracı Kaydet")

    if gonder:

        if not marka.strip() or not model.strip():
            st.error("Marka ve model alanları boş bırakılamaz.")

        elif fiyat <= 0:
            st.error("Fiyat sıfırdan büyük olmalıdır.")

        else:
            arac_id = arac_ekle(
                marka.strip(),
                model.strip(),
                int(yil),
                int(kilometre),
                yakit_turu,
                vites_turu,
                motor_hacmi,
                fiyat,
                aciklama
            )

            st.success(
                f"Araç başarıyla kaydedildi! Araç ID: {arac_id}"
            )

st.divider()


# ==================================================
# KAYITLI ARAÇLAR
# ==================================================

st.header("Sistemdeki Araçlar")

araclar = araclari_getir()

if araclar:

    st.write(f"Toplam kayıtlı araç sayısı: {len(araclar)}")

    for arac in araclar:

        with st.expander(
            f"{arac['marka']} {arac['model']} ({arac['yil']})"
        ):

            col1, col2 = st.columns(2)

            with col1:
                st.write(f"**Kilometre:** {arac['kilometre']:,} km")
                st.write(f"**Yakıt:** {arac['yakit_turu']}")
                st.write(f"**Vites:** {arac['vites_turu']}")

            with col2:
                st.write(f"**Motor:** {arac['motor_hacmi']} L")
                st.write(f"**Fiyat:** {arac['fiyat']:,.0f} TL")
                st.write(f"**Açıklama:** {arac['aciklama'] or '-'}")

            if st.button("Aracı Sil", key=f"sil_{arac['id']}"):

                if arac_sil(arac['id']):
                    st.success("Araç silindi.")
                    st.rerun()
                else:
                    st.error("Araç silinemedi.")

else:
    st.info("Henüz kayıtlı araç bulunmuyor.")

st.divider()


# ==================================================
# EKSPERTİZ VE HASAR KAYITLARI
# ==================================================

st.header("Ekspertiz ve Hasar Kayıtları")

araclar = araclari_getir()

if araclar:

    arac_secimleri = {
        f"{arac['marka']} {arac['model']} - {arac['yil']} (ID: {arac['id']})": arac['id']
        for arac in araclar
    }

    secilen_arac_adi = st.selectbox(
        "Ekspertiz bilgisi girilecek aracı seçin",
        options=list(arac_secimleri.keys())
    )

    arac_id = arac_secimleri[secilen_arac_adi]

    with st.form("ekspertiz_formu"):

        hasar_durumu = st.selectbox(
            "Hasar Durumu",
            [
                "Hasarsız",
                "Hafif Hasarlı",
                "Orta Hasarlı",
                "Ağır Hasarlı",
                "Bilinmiyor"
            ]
        )

        degisen_parca = st.text_input(
            "Değişen Parçalar",
            placeholder="Örnek: Sağ ön kapı, kaput"
        )

        boya_durumu = st.text_input(
            "Boya Durumu",
            placeholder="Örnek: Sol ön çamurluk boyalı"
        )

        ekspertiz_notu = st.text_area("Ekspertiz Notları")

        dogrulandi = st.checkbox(
            "Bu bilgiler güvenilir bir rapor veya belgeyle doğrulandı"
        )

        ekspertiz_gonder = st.form_submit_button("Ekspertiz Kaydet")

        if ekspertiz_gonder:

            kayit_id = ekspertiz_ekle(
                arac_id,
                hasar_durumu,
                degisen_parca,
                boya_durumu,
                ekspertiz_notu,
                dogrulandi
            )

            st.success(f"Ekspertiz kaydedildi! Kayıt ID: {kayit_id}")

    st.subheader("Seçilen Aracın Ekspertiz Geçmişi")

    kayitlar = ekspertizleri_getir(arac_id)

    if kayitlar:

        for kayit in kayitlar:

            with st.expander(f"Ekspertiz Kaydı #{kayit['id']}"):

                st.write("**Hasar durumu:**", kayit["hasar_durumu"])
                st.write("**Değişen parçalar:**", kayit["degisen_parca"] or "-")
                st.write("**Boya durumu:**", kayit["boya_durumu"] or "-")
                st.write("**Notlar:**", kayit["ekspertiz_notu"] or "-")

                st.write(
                    "**Doğrulandı mı?:**",
                    "Evet" if kayit["dogrulandi"] else "Hayır"
                )

    else:
        st.info("Bu araç için henüz ekspertiz kaydı bulunmuyor.")

else:
    st.info("Önce sisteme bir araç eklemelisiniz.")

st.divider()


# ==================================================
# BAKIM GEÇMİŞİ
# ==================================================

st.header("Araç Bakım Geçmişi")

araclar = araclari_getir()

if araclar:

    arac_secimleri = {
        f"{arac['marka']} {arac['model']} - {arac['yil']} (ID: {arac['id']})": arac['id']
        for arac in araclar
    }

    secilen_bakim_araci = st.selectbox(
        "Bakım kaydı girilecek aracı seçin",
        options=list(arac_secimleri.keys()),
        key="bakim_arac_secimi"
    )

    arac_id = arac_secimleri[secilen_bakim_araci]

    with st.form("bakim_formu"):

        bakim_tarihi = st.date_input("Bakım Tarihi")

        bakim_aciklamasi = st.selectbox(
            "Bakım Türü",
            [
                "Motor yağı değişimi",
                "Yağ filtresi değişimi",
                "Hava filtresi değişimi",
                "Lastik değişimi",
                "Fren bakımı",
                "Genel bakım",
                "Diğer"
            ]
        )

        ek_not = st.text_area("Bakım Açıklaması")

        maliyet = st.number_input(
            "Bakım Maliyeti (TL)",
            min_value=0.0,
            value=0.0,
            step=500.0
        )

        bakim_gonder = st.form_submit_button("Bakım Kaydet")

        if bakim_gonder:

            aciklama = bakim_aciklamasi

            if ek_not.strip():
                aciklama += " - " + ek_not.strip()

            kayit_id = bakim_ekle(
                arac_id,
                str(bakim_tarihi),
                aciklama,
                maliyet
            )

            st.success(f"Bakım kaydedildi! Kayıt ID: {kayit_id}")

    st.subheader("Seçilen Aracın Bakım Geçmişi")

    bakim_kayitlari = bakimlari_getir(arac_id)

    if bakim_kayitlari:

        for kayit in bakim_kayitlari:

            with st.expander(
                f"{kayit['bakim_tarihi']} - {kayit['bakim_aciklamasi']}"
            ):

                st.write("**Bakım Tarihi:**", kayit["bakim_tarihi"])
                st.write("**Açıklama:**", kayit["bakim_aciklamasi"])
                st.write("**Maliyet:**", f"{kayit['maliyet']:,.2f} TL")

    else:
        st.info("Bu araç için henüz bakım kaydı bulunmuyor.")

else:
    st.info("Önce sisteme bir araç eklemelisiniz.")

st.divider()


# ==================================================
# ARAÇ RİSK ANALİZİ
# ==================================================

st.header("Araç Risk Analizi")

araclar = araclari_getir()

if araclar:

    risk_arac_secimleri = {
        f"{arac['marka']} {arac['model']} - {arac['yil']} (ID: {arac['id']})": arac
        for arac in araclar
    }

    secilen_risk_araci = st.selectbox(
        "Risk analizi yapılacak aracı seçin",
        options=list(risk_arac_secimleri.keys()),
        key="risk_arac_secimi"
    )

    secilen_arac = risk_arac_secimleri[secilen_risk_araci]
    arac_id = secilen_arac["id"]

    if st.button("Risk Analizi Yap", key="risk_analiz_butonu"):

        ekspertiz_kayitlari = ekspertizleri_getir(arac_id)
        bakim_kayitlari = bakimlari_getir(arac_id)

        sonuc = risk_puani_hesapla(
            secilen_arac,
            ekspertiz_kayitlari,
            bakim_kayitlari
        )

        st.subheader("Analiz Sonucu")

        st.metric(
            label="Risk Puanı",
            value=f"{sonuc['puan']} / 100",
            delta=sonuc["seviye"]
        )

        st.progress(sonuc["puan"] / 100)

        st.subheader("Risk Değerlendirmesi")

        for neden in sonuc["nedenler"]:
            st.write("- ", neden)

        st.subheader("Öneriler")

        for oneri in sonuc["oneriler"]:
            st.write("- ", oneri)

        st.caption(
            "Bu sonuç girilen bilgilere dayalı ön değerlendirmedir. "
            "Profesyonel ekspertiz yerine geçmez."
        )

else:
    st.info("Risk analizi için önce bir araç eklemelisiniz.")

st.divider()


# ==================================================
# KAYITLI ARAÇLARIN FİYAT KARŞILAŞTIRMASI
# ==================================================

st.header("Kayıtlı Araçların Genel Fiyat Karşılaştırması")

araclar = araclari_getir()

if araclar:

    fiyat_arac_secimleri = {
        f"{arac['marka']} {arac['model']} - {arac['yil']} (ID: {arac['id']})": arac
        for arac in araclar
    }

    secilen_fiyat_araci = st.selectbox(
        "Fiyatı karşılaştırılacak aracı seçin",
        options=list(fiyat_arac_secimleri.keys()),
        key="fiyat_arac_secimi"
    )

    secilen_arac = fiyat_arac_secimleri[secilen_fiyat_araci]

    if st.button(
        "Kayıtlı Araçlarla Karşılaştır",
        key="kayitli_fiyat_karsilastir"
    ):

        sonuc = fiyat_karsilastir(secilen_arac, araclar)

        st.subheader("Genel Fiyat Analizi")

        if sonuc["ortalama_fiyat"] is not None:

            st.metric(
                "Seçilen Aracın Fiyatı",
                f"{secilen_arac['fiyat']:,.0f} TL"
            )

            st.metric(
                "Kayıtlı Araçların Ortalama Fiyatı",
                f"{sonuc['ortalama_fiyat']:,.0f} TL"
            )

            st.metric(
                "Fiyat Farkı",
                f"{sonuc['fiyat_farki']:+,.0f} TL"
            )

            st.write("**Değerlendirme:**", sonuc["durum"])

            st.write(
                "**Karşılaştırılan araç sayısı:**",
                sonuc["benzer_arac_sayisi"]
            )

        else:
            st.warning(sonuc["mesaj"])

        st.caption(
            "Bu bölüm sistemde kayıtlı araçların fiyatlarını karşılaştırır. "
            "Tek başına gerçek piyasa değerini göstermez."
        )

else:
    st.info("Fiyat karşılaştırması için önce araç eklemelisiniz.")

st.divider()


# ==================================================
# OTOMATİK PİYASA EMSAL ANALİZİ
# ==================================================

st.header("Otomatik Piyasa Emsal Analizi")

st.write(
    "Sistem, veri setindeki araç ilanlarını kullanarak "
    "seçilen araçla benzer özellikteki araçları otomatik bulur."
)

st.info(
    "Kullanılan veri seti: 253.344 araç ilanı. "
    "Veri dönemi: Aralık 2025. "
    "Bu bölüm canlı ilan bağlantısı değildir."
)

araclar = araclari_getir()

if araclar:

    piyasa_arac_secimleri = {
        f"{arac['marka']} {arac['model']} - {arac['yil']} (ID: {arac['id']})": arac
        for arac in araclar
    }

    secilen_piyasa_araci_adi = st.selectbox(
        "Piyasa analizi yapılacak aracı seçin",
        options=list(piyasa_arac_secimleri.keys()),
        key="piyasa_arac_secimi"
    )

    secilen_piyasa_araci = piyasa_arac_secimleri[
        secilen_piyasa_araci_adi
    ]

    st.write("**Seçilen araç bilgileri**")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Marka / Model",
            f"{secilen_piyasa_araci['marka']} "
            f"{secilen_piyasa_araci['model']}"
        )

    with col2:
        st.metric("Model Yılı", str(secilen_piyasa_araci["yil"]))

    with col3:
        st.metric(
            "Kilometre",
            f"{secilen_piyasa_araci['kilometre']:,} km"
        )

    st.metric(
        "İlan Fiyatı",
        f"{secilen_piyasa_araci['fiyat']:,.0f} TL"
    )

    if st.button(
        "Otomatik Piyasa Analizi Yap",
        key="otomatik_piyasa_analizi"
    ):

        try:

            sonuc = piyasa_analizi_yap(
                dict(secilen_piyasa_araci)
            )

            st.subheader("Piyasa Analizi Sonucu")

            if sonuc["ilan_sayisi"] > 0:

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Emsal İlan Sayısı", sonuc["ilan_sayisi"])

                with col2:
                    st.metric(
                        "Ortalama Fiyat",
                        f"{sonuc['ortalama']:,.0f} TL"
                    )

                with col3:
                    st.metric(
                        "Medyan Fiyat",
                        f"{sonuc['medyan']:,.0f} TL"
                    )

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "En Düşük Emsal Fiyatı",
                        f"{sonuc['minimum']:,.0f} TL"
                    )

                with col2:
                    st.metric(
                        "En Yüksek Emsal Fiyatı",
                        f"{sonuc['maksimum']:,.0f} TL"
                    )

                st.divider()

                st.metric(
                    "Seçilen Araç ile Medyan Fiyat Farkı",
                    f"{sonuc['fiyat_farki']:+,.0f} TL"
                )

                st.write(
                    "**Piyasa Değerlendirmesi:**",
                    sonuc["durum"]
                )

                if sonuc["fiyat_farki"] < 0:
                    st.success(
                        "Seçilen aracın fiyatı veri setindeki "
                        "emsal araçların medyan fiyatının altında."
                    )

                elif sonuc["fiyat_farki"] > 0:
                    st.warning(
                        "Seçilen aracın fiyatı veri setindeki "
                        "emsal araçların medyan fiyatının üzerinde."
                    )

                else:
                    st.info(
                        "Seçilen aracın fiyatı emsal medyanıyla aynı."
                    )

                st.caption(
                    f"Veri tarihi: {sonuc['veri_tarihi']}. "
                    "Emsaller aynı marka ve modelde, "
                    "±2 model yılı ve ±50.000 km aralığında seçilmiştir. "
                    "Sonuçlar ilan fiyatlarına dayanır; "
                    "aracın gerçek satış değerini garanti etmez."
                )

            else:

                st.warning(
                    "Bu araç için belirtilen yıl ve kilometre "
                    "aralığında yeterli emsal ilan bulunamadı."
                )

                st.info(
                    "Farklı model yılı veya kilometre aralığında "
                    "yeniden değerlendirme yapılması gerekebilir."
                )

        except FileNotFoundError as hata:
            st.error(str(hata))

        except Exception as hata:
            st.error(f"Piyasa analizi sırasında hata oluştu: {hata}")

else:
    st.info("Piyasa analizi için önce bir araç eklemelisiniz.")

st.divider()


# ==================================================
# KULLANICI TERCİHLERİNE GÖRE ARAÇ SIRALAMA
# ==================================================

st.header("Bütçeye ve Tercihlere Göre Araç Önerileri")

araclar = araclari_getir()

if araclar:

    with st.form("arac_tercih_formu"):

        butce = st.number_input(
            "Maksimum Bütçeniz (TL)",
            min_value=1.0,
            value=1500000.0,
            step=50000.0
        )

        yakit_tercihi = st.selectbox(
            "Yakıt Tercihiniz",
            [
                "Farketmez",
                "Benzin",
                "Dizel",
                "LPG",
                "Hibrit",
                "Elektrik"
            ]
        )

        vites_tercihi = st.selectbox(
            "Vites Tercihiniz",
            [
                "Farketmez",
                "Manuel",
                "Otomatik",
                "Yarı Otomatik"
            ]
        )

        siralama_gonder = st.form_submit_button(
            "Bana Uygun Araçları Bul"
        )

    if siralama_gonder:

        risk_sonuclari = {}

        for arac in araclar:

            ekspertiz_kayitlari = ekspertizleri_getir(arac["id"])
            bakim_kayitlari = bakimlari_getir(arac["id"])

            risk_sonucu = risk_puani_hesapla(
                arac,
                ekspertiz_kayitlari,
                bakim_kayitlari
            )

            risk_sonuclari[arac["id"]] = risk_sonucu

        uygun_araclar = araclari_sirala(
            araclar,
            butce,
            yakit_tercihi,
            vites_tercihi,
            risk_sonuclari
        )

        st.subheader("Size Uygun Araçlar")

        if uygun_araclar:

            st.success(f"{len(uygun_araclar)} uygun araç bulundu.")

            for sira, sonuc in enumerate(uygun_araclar, start=1):

                arac = sonuc["arac"]

                with st.expander(
                    f"{sira}. {arac['marka']} "
                    f"{arac['model']} - {arac['yil']}"
                ):

                    st.write("**Fiyat:**", f"{arac['fiyat']:,.0f} TL")
                    st.write("**Kilometre:**", f"{arac['kilometre']:,} km")
                    st.write("**Yakıt:**", arac["yakit_turu"])
                    st.write("**Vites:**", arac["vites_turu"])

                    st.write(
                        "**Risk Puanı:**",
                        f"{sonuc['risk_puani']} / 100"
                    )

                    st.write(
                        "**Risk Seviyesi:**",
                        sonuc["risk_seviyesi"]
                    )

                    ekspertizler = ekspertizleri_getir(arac["id"])
                    bakimlar = bakimlari_getir(arac["id"])

                    risk_sonucu = risk_puani_hesapla(
                        arac,
                        ekspertizler,
                        bakimlar
                    )

                    fiyat_sonucu = fiyat_karsilastir(
                        arac,
                        araclar
                    )

                    aciklama = arac_onerisi_acikla(
                        arac,
                        risk_sonucu,
                        fiyat_sonucu
                    )

                    st.markdown("### Bu araç neden önerildi?")

                    for neden in aciklama["onerilme_nedenleri"]:
                        st.write(f"• {neden}")

                    st.markdown("### Dikkat edilmesi gerekenler")

                    for dikkat in aciklama["dikkat_edilecekler"]:
                        st.warning(dikkat)

        else:

            st.warning(
                "Girdiğiniz tercihlere uygun araç bulunamadı."
            )

else:
    st.info("Öneri almak için önce sisteme araç eklemelisiniz.")

st.divider()


# ==================================================
# TOPLAM SAHİP OLMA MALİYETİ
# ==================================================

st.header("Araç Toplam Sahip Olma Maliyeti")

araclar = araclari_getir()

if araclar:

    maliyet_arac_secimleri = {
        f"{arac['marka']} {arac['model']} - {arac['yil']} (ID: {arac['id']})": arac
        for arac in araclar
    }

    secilen_maliyet_araci = st.selectbox(
        "Maliyeti hesaplanacak aracı seçin",
        options=list(maliyet_arac_secimleri.keys()),
        key="maliyet_arac_secimi"
    )

    secilen_arac = maliyet_arac_secimleri[secilen_maliyet_araci]

    st.subheader("Kullanım Bilgileri")

    yillik_kilometre = st.number_input(
        "Yıllık Yapılacak Kilometre",
        min_value=1000,
        value=15000,
        step=1000
    )

    yakit_tuketimi = st.number_input(
        "100 km'deki Yakıt Tüketimi (Litre)",
        min_value=0.1,
        value=7.0,
        step=0.1
    )

    yakit_litre_fiyati = st.number_input(
        "Yakıtın Litre Fiyatı (TL)",
        min_value=0.1,
        value=50.0,
        step=1.0
    )

    yillik_bakim_tahmini = st.number_input(
        "Tahmini Yıllık Bakım Bütçesi (TL)",
        min_value=0.0,
        value=10000.0,
        step=1000.0
    )

    tahmin_suresi = st.number_input(
        "Hesaplama Süresi (Yıl)",
        min_value=1,
        max_value=10,
        value=3
    )

    if st.button("Toplam Maliyeti Hesapla"):

        bakim_kayitlari = bakimlari_getir(secilen_arac["id"])

        sonuc = toplam_maliyet_hesapla(
            secilen_arac,
            bakim_kayitlari,
            yillik_kilometre,
            yakit_tuketimi,
            yakit_litre_fiyati,
            yillik_bakim_tahmini,
            tahmin_suresi
        )

        st.subheader("Maliyet Analizi Sonucu")

        st.metric(
            "Yıllık Yakıt Maliyeti",
            f"{sonuc['yillik_yakit_maliyeti']:,.2f} TL"
        )

        st.metric(
            "Kayıtlı Bakım Harcamaları Toplamı",
            f"{sonuc['kayitli_bakim_toplami']:,.2f} TL"
        )

        st.metric(
            "Tahmini Yıllık Bakım Bütçesi",
            f"{sonuc['yillik_bakim_tahmini']:,.2f} TL"
        )

        st.metric(
            f"{tahmin_suresi} Yıllık Toplam Yakıt Maliyeti",
            f"{sonuc['toplam_yakit_maliyeti']:,.2f} TL"
        )

        st.metric(
            f"{tahmin_suresi} Yıllık Tahmini Bakım Maliyeti",
            f"{sonuc['tahmini_bakim_maliyeti']:,.2f} TL"
        )

        st.divider()

        st.metric(
            "Araç Dahil Toplam Sahip Olma Maliyeti",
            f"{sonuc['toplam_maliyet']:,.2f} TL"
        )

        st.caption(
            "Bakım bütçesi kullanıcı tahminidir. Kayıtlı bakım "
            "harcamaları geçmiş kayıtların toplamını gösterir. "
            "Vergi, sigorta ve değer kaybı bu hesaplamaya dahil değildir."
        )

else:
    st.info("Maliyet hesaplamak için önce sisteme araç eklemelisiniz.")


# ==================================================
# PDF RAPORLAMA
# ==================================================

st.divider()
st.header("PDF Araç Analiz Raporu")

araclar = araclari_getir()

if araclar:

    pdf_arac_secimleri = {
        f"{arac['marka']} {arac['model']} - {arac['yil']} (ID: {arac['id']})": arac
        for arac in araclar
    }

    secilen_pdf_araci = st.selectbox(
        "PDF raporu oluşturulacak aracı seçin",
        options=list(pdf_arac_secimleri.keys()),
        key="pdf_arac_secimi"
    )

    pdf_araci = pdf_arac_secimleri[secilen_pdf_araci]

    if st.button(
        "PDF Raporunu Oluştur ve Kaydet",
        key="pdf_olustur"
    ):

        try:

            pdf_ekspertizler = ekspertizleri_getir(pdf_araci["id"])
            pdf_bakimlar = bakimlari_getir(pdf_araci["id"])

            pdf_risk_sonucu = risk_puani_hesapla(
                pdf_araci,
                pdf_ekspertizler,
                pdf_bakimlar
            )

            pdf_fiyat_sonucu = fiyat_karsilastir(
                pdf_araci,
                araclar
            )

            # PDF RAPORUNU OLUŞTUR
            # report.py fonksiyonuna yalnızca desteklediği
            # fiyat_sonucu parametresi gönderiliyor.

            pdf_verisi = pdf_raporu_olustur(
                pdf_araci,
                pdf_ekspertizler,
                pdf_bakimlar,
                pdf_risk_sonucu,
                fiyat_sonucu=pdf_fiyat_sonucu
            )

            if not isinstance(pdf_verisi, bytes):
                pdf_verisi = bytes(pdf_verisi)

            if not pdf_verisi.startswith(b"%PDF-"):

                st.error("Geçerli bir PDF oluşturulamadı.")

            else:

                rapor_klasoru = (
                    Path(__file__).resolve().parent / "raporlar"
                )

                rapor_klasoru.mkdir(
                    parents=True,
                    exist_ok=True
                )

                pdf_yolu = rapor_klasoru / (
                    f"arac_raporu_{pdf_araci['id']}.pdf"
                )

                pdf_yolu.write_bytes(pdf_verisi)

                st.session_state["pdf_yolu"] = str(pdf_yolu)
                st.session_state["pdf_verisi"] = pdf_verisi

                st.success(
                    "PDF raporu başarıyla oluşturuldu ve kaydedildi!"
                )

        except Exception as hata:

            st.error(f"PDF oluşturma hatası: {hata}")

    if "pdf_yolu" in st.session_state:

        st.write("Kaydedilen dosyanın konumu:")

        st.code(st.session_state["pdf_yolu"])

        st.download_button(
            label="📥 PDF Raporunu İndir",
            data=st.session_state["pdf_verisi"],
            file_name=f"arac_raporu_{pdf_araci['id']}.pdf",
            mime="application/pdf",
            key="pdf_indir"
        )

else:
    st.info(
        "PDF raporu oluşturmak için önce sisteme araç eklemelisiniz."
    )
