
def arac_onerisi_acikla(arac, risk_sonucu, fiyat_sonucu=None):
    """
    Aracın neden önerildiğini ve dikkat edilmesi gereken noktaları açıklar.
    """

    nedenler = []
    dikkat_edilecekler = []

    # Araç bilgileri
    nedenler.append(
        f"Araç {arac['yil']} model ve {arac['kilometre']:,} km kilometrede."
    )

    # Risk değerlendirmesi
    if risk_sonucu["puan"] <= 20:
        nedenler.append("Risk puanı düşük seviyede.")
    elif risk_sonucu["puan"] <= 45:
        nedenler.append("Risk puanı orta seviyede.")
    else:
        dikkat_edilecekler.append(
            f"Aracın risk puanı {risk_sonucu['puan']} ve risk seviyesi "
            f"{risk_sonucu['seviye']}."
        )

    # Risk analizindeki nedenleri ekle
    for neden in risk_sonucu["nedenler"]:
        dikkat_edilecekler.append(neden)

    # Fiyat değerlendirmesi
    if fiyat_sonucu:
        if fiyat_sonucu["durum"] == "Ortalamanın Altında":
            nedenler.append("Kayıtlı benzer araçların ortalama fiyatının altında.")
        elif fiyat_sonucu["durum"] == "Ortalamanın Üzerinde":
            dikkat_edilecekler.append(
                "Araç fiyatı kayıtlı benzer araçların ortalamasının üzerinde."
            )
        elif fiyat_sonucu["durum"] == "Yetersiz Veri":
            dikkat_edilecekler.append(
                "Fiyat karşılaştırması için yeterli benzer araç verisi yok."
            )

    # Ekspertiz ve bakım kontrolü
    if risk_sonucu["puan"] > 45:
        dikkat_edilecekler.append(
            "Satın almadan önce ayrıntılı ekspertiz kontrolü yapılmalı."
        )

    if not nedenler:
        nedenler.append("Araç mevcut tercihlere göre değerlendirilmiştir.")

    if not dikkat_edilecekler:
        dikkat_edilecekler.append(
            "Yine de satın almadan önce araç ve belgeleri kontrol edilmelidir."
        )

    return {
        "onerilme_nedenleri": nedenler,
        "dikkat_edilecekler": dikkat_edilecekler
    }
