
def toplam_maliyet_hesapla(
    arac,
    bakim_kayitlari,
    yillik_kilometre,
    yakit_tuketimi,
    yakit_litre_fiyati,
    yillik_bakim_tahmini,
    tahmin_suresi
):
    # Yıllık yakıt tüketimi
    yillik_yakit = (
        yillik_kilometre * yakit_tuketimi
    ) / 100

    # Yıllık yakıt maliyeti
    yillik_yakit_maliyeti = (
        yillik_yakit * yakit_litre_fiyati
    )

    # Geçmiş bakım kayıtlarının toplam maliyeti
    kayitli_bakim_toplami = sum(
        kayit["maliyet"]
        for kayit in bakim_kayitlari
    )

    # Tahmini toplam yakıt maliyeti
    toplam_yakit_maliyeti = (
        yillik_yakit_maliyeti * tahmin_suresi
    )

    # Tahmini toplam bakım maliyeti
    tahmini_bakim_maliyeti = (
        yillik_bakim_tahmini * tahmin_suresi
    )

    # Toplam sahip olma maliyeti
    toplam_maliyet = (
        arac["fiyat"]
        + toplam_yakit_maliyeti
        + tahmini_bakim_maliyeti
    )

    return {
        "yillik_yakit_maliyeti": yillik_yakit_maliyeti,
        "kayitli_bakim_toplami": kayitli_bakim_toplami,
        "yillik_bakim_tahmini": yillik_bakim_tahmini,
        "toplam_yakit_maliyeti": toplam_yakit_maliyeti,
        "tahmini_bakim_maliyeti": tahmini_bakim_maliyeti,
        "toplam_maliyet": toplam_maliyet
    }
