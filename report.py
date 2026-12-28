
from io import BytesIO
from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    HRFlowable
)


# KURUMSAL RENKLER
LACIVERT = colors.HexColor("#142D4E")
MAVI = colors.HexColor("#2471A3")
ACIK_MAVI = colors.HexColor("#EAF3F8")
ACIK_GRI = colors.HexColor("#F3F5F7")
KOYU_GRI = colors.HexColor("#455A64")
YESIL = colors.HexColor("#218838")
TURUNCU = colors.HexColor("#D68910")
KIRMIZI = colors.HexColor("#C0392B")


def pdf_raporu_olustur(
    arac,
    ekspertiz_kayitlari,
    bakim_kayitlari,
    risk_sonucu,
    maliyet_sonucu=None,
    fiyat_sonucu=None,
    piyasa_sonucu=None
):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=2.2 * cm,
        bottomMargin=2 * cm,
        title="İkinci El Araç Risk Analiz Raporu",
        author="İkinci El Araç Risk Analiz Sistemi"
    )

    # TÜRKÇE KARAKTER DESTEKLİ YAZI TİPLERİ
    font_yolu = Path("C:/Windows/Fonts/arial.ttf")
    kalin_font_yolu = Path("C:/Windows/Fonts/arialbd.ttf")

    if font_yolu.exists() and kalin_font_yolu.exists():

        if "Arial" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(
                TTFont("Arial", str(font_yolu))
            )

        if "Arial-Bold" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(
                TTFont("Arial-Bold", str(kalin_font_yolu))
            )

        normal_font = "Arial"
        bold_font = "Arial-Bold"

    else:
        normal_font = "Helvetica"
        bold_font = "Helvetica-Bold"

    stiller = getSampleStyleSheet()

    # METİN STİLLERİ
    kapak_baslik = ParagraphStyle(
        "KapakBaslik",
        parent=stiller["Title"],
        fontName=bold_font,
        fontSize=24,
        leading=32,
        textColor=LACIVERT,
        alignment=TA_CENTER,
        spaceAfter=15
    )

    kapak_alt_baslik = ParagraphStyle(
        "KapakAltBaslik",
        parent=stiller["Normal"],
        fontName=normal_font,
        fontSize=12,
        leading=18,
        textColor=KOYU_GRI,
        alignment=TA_CENTER
    )

    bolum_stili = ParagraphStyle(
        "BolumBaslik",
        parent=stiller["Heading2"],
        fontName=bold_font,
        fontSize=13,
        leading=18,
        textColor=LACIVERT,
        spaceBefore=12,
        spaceAfter=9
    )

    metin_stili = ParagraphStyle(
        "NormalMetin",
        parent=stiller["Normal"],
        fontName=normal_font,
        fontSize=9,
        leading=14,
        textColor=KOYU_GRI
    )

    kucuk_metin = ParagraphStyle(
        "KucukMetin",
        parent=metin_stili,
        fontSize=8,
        leading=11
    )

    tablo_metin = ParagraphStyle(
        "TabloMetin",
        parent=metin_stili,
        fontSize=8.5,
        leading=12
    )

    tablo_kalin = ParagraphStyle(
        "TabloKalin",
        parent=tablo_metin,
        fontName=bold_font,
        textColor=LACIVERT
    )

    tablo_baslik = ParagraphStyle(
        "TabloBaslik",
        parent=tablo_metin,
        fontName=bold_font,
        textColor=colors.white
    )

    ortali_metin = ParagraphStyle(
        "OrtaliMetin",
        parent=metin_stili,
        alignment=TA_CENTER
    )

    icerik = []

    # YARDIMCI FONKSİYONLAR
    def temizle(deger):

        if deger is None or deger == "":
            return "-"

        return escape(str(deger))

    def para(deger, stil=tablo_metin):

        return Paragraph(temizle(deger), stil)

    def para_sayi(deger):

        if deger is None:
            return "-"

        return f"{deger:,.2f} TL"

    def tablo_olustur(veriler, genislikler=None):

        if genislikler is None:
            genislikler = [5 * cm, 12 * cm]

        satirlar = []

        for satir in veriler:
            satirlar.append([
                para(satir[0], tablo_kalin),
                para(satir[1])
            ])

        tablo = Table(
            satirlar,
            colWidths=genislikler,
            repeatRows=0,
            hAlign="LEFT"
        )

        tablo.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), ACIK_MAVI),
            ("BACKGROUND", (1, 0), (1, -1), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D5DDE5")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
        ]))

        return tablo

    def bolum_basligi(metin):

        icerik.append(Paragraph(metin, bolum_stili))

        icerik.append(
            HRFlowable(
                width="100%",
                thickness=1,
                color=ACIK_MAVI,
                spaceAfter=9
            )
        )

    # KAPAK SAYFASI
    icerik.append(Spacer(1, 3 * cm))

    icerik.append(
        Paragraph(
            "İKİNCİ EL ARAÇ<br/>RİSK ANALİZ RAPORU",
            kapak_baslik
        )
    )

    icerik.append(
        Paragraph(
            "Araç değerlendirme ve analiz belgesi",
            kapak_alt_baslik
        )
    )

    icerik.append(Spacer(1, 1.5 * cm))

    icerik.append(
        HRFlowable(
            width="75%",
            thickness=2,
            color=MAVI,
            hAlign="CENTER",
            spaceAfter=25
        )
    )

    kapak_bilgileri = [
        ["ARAÇ", f"{arac['marka']} {arac['model']}"],
        ["MODEL YILI", temizle(arac["yil"])],
        ["KİLOMETRE", f"{arac['kilometre']:,} km"],
        ["İLAN FİYATI", f"{arac['fiyat']:,.0f} TL"],
        ["RAPOR TARİHİ", datetime.now().strftime("%d.%m.%Y")]
    ]

    kapak_tablo = []

    for baslik, deger in kapak_bilgileri:
        kapak_tablo.append([
            para(baslik, tablo_kalin),
            para(deger, tablo_metin)
        ])

    kapak_tablo = Table(
        kapak_tablo,
        colWidths=[5 * cm, 10 * cm],
        hAlign="CENTER"
    )

    kapak_tablo.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), ACIK_MAVI),
        ("BACKGROUND", (1, 0), (1, -1), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D5DDE5")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12)
    ]))

    icerik.append(kapak_tablo)

    icerik.append(Spacer(1, 3 * cm))

    icerik.append(
        Paragraph(
            "Bu rapor, sisteme girilen araç, ekspertiz ve bakım "
            "bilgileri kullanılarak otomatik oluşturulmuştur.",
            ortali_metin
        )
    )

    icerik.append(PageBreak())

    # 1. ARAÇ BİLGİLERİ
    bolum_basligi("1. ARAÇ BİLGİLERİ")

    arac_bilgileri = [
        ["Marka", arac["marka"]],
        ["Model", arac["model"]],
        ["Model Yılı", arac["yil"]],
        ["Kilometre", f"{arac['kilometre']:,} km"],
        ["Yakıt Türü", arac["yakit_turu"]],
        ["Vites Türü", arac["vites_turu"]],
        ["Motor Hacmi", f"{arac['motor_hacmi']} L"],
        ["İlan Fiyatı", f"{arac['fiyat']:,.0f} TL"],
        ["Açıklama", arac.get("aciklama") or "-"]
    ]

    icerik.append(tablo_olustur(arac_bilgileri))

    # 2. RİSK ANALİZİ
    bolum_basligi("2. RİSK ANALİZİ")

    risk_puani = risk_sonucu["puan"]
    risk_seviyesi = risk_sonucu["seviye"]

    risk_bilgileri = [
        ["Risk Puanı", f"{risk_puani} / 100"],
        ["Risk Seviyesi", risk_seviyesi]
    ]

    icerik.append(tablo_olustur(risk_bilgileri))

    if risk_puani <= 30:
        risk_rengi = YESIL
    elif risk_puani <= 60:
        risk_rengi = TURUNCU
    else:
        risk_rengi = KIRMIZI

    risk_gosterge = Table(
        [[
            Paragraph(
                f"<b>RİSK PUANI: {risk_puani} / 100</b>",
                ParagraphStyle(
                    "RiskGosterge",
                    fontName=bold_font,
                    fontSize=13,
                    textColor=colors.white,
                    alignment=TA_CENTER
                )
            )
        ]],
        colWidths=[17 * cm]
    )

    risk_gosterge.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), risk_rengi),
        ("BOX", (0, 0), (-1, -1), 0, risk_rengi),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12)
    ]))

    icerik.append(Spacer(1, 10))
    icerik.append(risk_gosterge)
    icerik.append(Spacer(1, 10))

    icerik.append(
        Paragraph("<b>Risk Nedenleri</b>", metin_stili)
    )

    if risk_sonucu.get("nedenler"):

        for neden in risk_sonucu["nedenler"]:
            icerik.append(
                Paragraph(
                    "• " + temizle(neden),
                    metin_stili
                )
            )

    else:
        icerik.append(
            Paragraph("Kayıt bulunmuyor.", metin_stili)
        )

    icerik.append(Spacer(1, 8))

    icerik.append(
        Paragraph("<b>Öneriler</b>", metin_stili)
    )

    if risk_sonucu.get("oneriler"):

        for oneri in risk_sonucu["oneriler"]:
            icerik.append(
                Paragraph(
                    "• " + temizle(oneri),
                    metin_stili
                )
            )

    else:
        icerik.append(
            Paragraph("Öneri bulunmuyor.", metin_stili)
        )

    # 3. EKSPERTİZ VE HASAR GEÇMİŞİ
    bolum_basligi("3. EKSPERTİZ VE HASAR GEÇMİŞİ")

    if ekspertiz_kayitlari:

        for sira, kayit in enumerate(ekspertiz_kayitlari, start=1):

            icerik.append(
                Paragraph(
                    f"<b>Ekspertiz Kaydı #{sira}</b>",
                    metin_stili
                )
            )

            bilgiler = [
                ["Hasar Durumu", kayit["hasar_durumu"]],
                ["Değişen Parçalar", kayit["degisen_parca"]],
                ["Boya Durumu", kayit["boya_durumu"]],
                ["Ekspertiz Notu", kayit["ekspertiz_notu"]],
                [
                    "Doğrulandı mı?",
                    "Evet" if kayit["dogrulandi"] else "Hayır"
                ]
            ]

            icerik.append(tablo_olustur(bilgiler))
            icerik.append(Spacer(1, 10))

    else:
        icerik.append(
            Paragraph(
                "Bu araç için ekspertiz kaydı bulunmuyor.",
                metin_stili
            )
        )

    # 4. BAKIM GEÇMİŞİ
    bolum_basligi("4. BAKIM GEÇMİŞİ")

    if bakim_kayitlari:

        bakim_verileri = [[
            para("TARİH", tablo_baslik),
            para("BAKIM AÇIKLAMASI", tablo_baslik),
            para("MALİYET", tablo_baslik)
        ]]

        for kayit in bakim_kayitlari:

            bakim_verileri.append([
                para(kayit["bakim_tarihi"]),
                para(kayit["bakim_aciklamasi"]),
                para(para_sayi(kayit["maliyet"]))
            ])

        bakim_tablo = Table(
            bakim_verileri,
            colWidths=[3.2 * cm, 8.3 * cm, 5.5 * cm],
            repeatRows=1
        )

        bakim_tablo.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), LACIVERT),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                ACIK_GRI
            ]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D5DDE5")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
        ]))

        icerik.append(bakim_tablo)

    else:
        icerik.append(
            Paragraph(
                "Bu araç için bakım kaydı bulunmuyor.",
                metin_stili
            )
        )

    # 5. FİYAT KARŞILAŞTIRMASI
    if fiyat_sonucu is not None:

        bolum_basligi("5. FİYAT KARŞILAŞTIRMASI")

        if fiyat_sonucu.get("ortalama_fiyat") is not None:

            fiyat_bilgileri = [
                [
                    "Benzer Araçların Ortalama Fiyatı",
                    f"{fiyat_sonucu['ortalama_fiyat']:,.0f} TL"
                ],
                [
                    "Fiyat Farkı",
                    f"{fiyat_sonucu['fiyat_farki']:+,.0f} TL"
                ],
                [
                    "Değerlendirme",
                    fiyat_sonucu["durum"]
                ],
                [
                    "Benzer Araç Sayısı",
                    fiyat_sonucu["benzer_arac_sayisi"]
                ]
            ]

            icerik.append(tablo_olustur(fiyat_bilgileri))

        else:
            icerik.append(
                Paragraph(
                    temizle(fiyat_sonucu.get("mesaj")),
                    metin_stili
                )
            )

    # 6. OTOMATİK PİYASA EMSAL ANALİZİ
    if piyasa_sonucu is not None:

        bolum_basligi("6. OTOMATİK PİYASA EMSAL ANALİZİ")

        if piyasa_sonucu.get("ilan_sayisi", 0) > 0:

            piyasa_bilgileri = [
                [
                    "Emsal İlan Sayısı",
                    piyasa_sonucu["ilan_sayisi"]
                ],
                [
                    "Ortalama Emsal Fiyatı",
                    f"{piyasa_sonucu['ortalama']:,.0f} TL"
                ],
                [
                    "Medyan Emsal Fiyatı",
                    f"{piyasa_sonucu['medyan']:,.0f} TL"
                ],
                [
                    "En Düşük Emsal Fiyatı",
                    f"{piyasa_sonucu['minimum']:,.0f} TL"
                ],
                [
                    "En Yüksek Emsal Fiyatı",
                    f"{piyasa_sonucu['maksimum']:,.0f} TL"
                ],
                [
                    "Medyan Fiyat Farkı",
                    f"{piyasa_sonucu['fiyat_farki']:+,.0f} TL"
                ],
                [
                    "Piyasa Değerlendirmesi",
                    piyasa_sonucu["durum"]
                ],
                [
                    "Veri Tarihi",
                    piyasa_sonucu["veri_tarihi"]
                ]
            ]

            icerik.append(tablo_olustur(piyasa_bilgileri))

            icerik.append(Spacer(1, 8))

            icerik.append(
                Paragraph(
                    "Emsaller aynı marka ve modelde, "
                    "±2 model yılı ve ±50.000 km aralığında "
                    "seçilmiştir. Veriler Aralık 2025 dönemine "
                    "ait ilan fiyatlarını içerir; canlı piyasa "
                    "verisi değildir. İlan fiyatları gerçek satış "
                    "fiyatlarını temsil etmeyebilir.",
                    kucuk_metin
                )
            )

        else:

            icerik.append(
                Paragraph(
                    "Bu araç için uygun emsal ilan bulunamadı. "
                    "Bu nedenle otomatik piyasa karşılaştırması "
                    "yapılamadı.",
                    metin_stili
                )
            )

    # 7. TOPLAM SAHİP OLMA MALİYETİ
    if maliyet_sonucu is not None:

        bolum_basligi("7. TOPLAM SAHİP OLMA MALİYETİ")

        maliyet_bilgileri = [
            [
                "Yıllık Yakıt Maliyeti",
                para_sayi(maliyet_sonucu["yillik_yakit_maliyeti"])
            ],
            [
                "Kayıtlı Bakım Harcamaları",
                para_sayi(maliyet_sonucu["kayitli_bakim_toplami"])
            ],
            [
                "Toplam Yakıt Maliyeti",
                para_sayi(maliyet_sonucu["toplam_yakit_maliyeti"])
            ],
            [
                "Tahmini Bakım Maliyeti",
                para_sayi(maliyet_sonucu["tahmini_bakim_maliyeti"])
            ],
            [
                "Toplam Sahip Olma Maliyeti",
                para_sayi(maliyet_sonucu["toplam_maliyet"])
            ]
        ]

        icerik.append(tablo_olustur(maliyet_bilgileri))

    # 8. GENEL DEĞERLENDİRME
    bolum_basligi("8. GENEL DEĞERLENDİRME")

    icerik.append(
        Paragraph(
            "Bu rapor, sisteme girilen araç bilgileri, ekspertiz "
            "kayıtları, bakım geçmişi ve mevcutsa piyasa emsal "
            "verileri kullanılarak hazırlanmıştır. Risk puanı, "
            "kayıtlı veriler üzerinden yapılan otomatik bir ön "
            "değerlendirmedir.",
            metin_stili
        )
    )

    icerik.append(Spacer(1, 8))

    icerik.append(
        Paragraph(
            "ÖNEMLİ UYARI: Bu rapor profesyonel ekspertiz yerine "
            "geçmez. Araç satın almadan önce bağımsız ekspertiz "
            "yaptırılması ve araç bilgilerinin belgelerle "
            "doğrulanması önerilir.",
            metin_stili
        )
    )

    # SAYFA ÜSTÜ VE ALTI
    def sayfa_tasarimi(canvas, belge):

        canvas.saveState()

        sayfa_no = canvas.getPageNumber()

        if sayfa_no > 1:

            canvas.setStrokeColor(ACIK_MAVI)
            canvas.setLineWidth(0.7)

            canvas.line(
                1.8 * cm,
                A4[1] - 1.35 * cm,
                A4[0] - 1.8 * cm,
                A4[1] - 1.35 * cm
            )

            canvas.setFont(bold_font, 8)
            canvas.setFillColor(LACIVERT)

            canvas.drawString(
                1.8 * cm,
                A4[1] - 1.05 * cm,
                "İKİNCİ EL ARAÇ RİSK ANALİZ SİSTEMİ"
            )

        canvas.setStrokeColor(ACIK_MAVI)
        canvas.setLineWidth(0.7)

        canvas.line(
            1.8 * cm,
            1.35 * cm,
            A4[0] - 1.8 * cm,
            1.35 * cm
        )

        canvas.setFont(normal_font, 8)
        canvas.setFillColor(KOYU_GRI)

        canvas.drawString(
            1.8 * cm,
            0.95 * cm,
            "Araç Analiz Raporu"
        )

        canvas.drawRightString(
            A4[0] - 1.8 * cm,
            0.95 * cm,
            f"Sayfa {sayfa_no}"
        )

        canvas.restoreState()

    # PDF OLUŞTUR
    doc.build(
        icerik,
        onFirstPage=sayfa_tasarimi,
        onLaterPages=sayfa_tasarimi
    )

    pdf_dosyasi = buffer.getvalue()

    buffer.close()

    return pdf_dosyasi
