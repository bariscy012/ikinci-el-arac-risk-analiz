
def fiyat_karsilastir(secilen_arac, tum_araclar):

    diger_araclar = []

    for arac in tum_araclar:

        if arac["id"] != secilen_arac["id"]:
            diger_araclar.append(arac)

    if not diger_araclar:
        return {
            "durum": "Yetersiz Veri",
            "ortalama_fiyat": None,
            "fiyat_farki": None,
            "benzer_arac_sayisi": 0,
            "mesaj": "Karşılaştırma için başka kayıtlı araç bulunamadı."
        }

    fiyatlar = [
        float(arac["fiyat"])
        for arac in diger_araclar
        if arac["fiyat"] is not None and float(arac["fiyat"]) > 0
    ]

    if not fiyatlar:
        return {
            "durum": "Yetersiz Veri",
            "ortalama_fiyat": None,
            "fiyat_farki": None,
            "benzer_arac_sayisi": 0,
            "mesaj": "Karşılaştırılabilecek geçerli araç fiyatı bulunamadı."
        }

    ortalama_fiyat = sum(fiyatlar) / len(fiyatlar)

    secilen_fiyat = float(secilen_arac["fiyat"])

    fiyat_farki = secilen_fiyat - ortalama_fiyat

    if fiyat_farki > 0:
        durum = "Ortalamanın Üzerinde"
    elif fiyat_farki < 0:
        durum = "Ortalamanın Altında"
    else:
        durum = "Ortalama Seviyesinde"

    return {
        "durum": durum,
        "ortalama_fiyat": ortalama_fiyat,
        "fiyat_farki": fiyat_farki,
        "benzer_arac_sayisi": len(fiyatlar),
        "mesaj": "Tüm farklı marka ve modellerdeki kayıtlı araçlar karşılaştırıldı."
    }
