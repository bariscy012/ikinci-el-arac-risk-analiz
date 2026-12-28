def araclari_sirala(araclar, butce, yakit_tercihi, vites_tercihi, risk_sonuclari):

    uygun_araclar = []

    for arac in araclar:

        # Bütçe kontrolü
        if arac["fiyat"] > butce:
            continue

        # Yakıt tercihi kontrolü
        if yakit_tercihi != "Farketmez":
            if arac["yakit_turu"] != yakit_tercihi:
                continue

        # Vites tercihi kontrolü
        if vites_tercihi != "Farketmez":
            if arac["vites_turu"] != vites_tercihi:
                continue

        # Aracın risk puanını bul
        risk_sonucu = risk_sonuclari.get(arac["id"])

        if risk_sonucu is None:
            continue

        uygun_araclar.append({
            "arac": arac,
            "risk_puani": risk_sonucu["puan"],
            "risk_seviyesi": risk_sonucu["seviye"]
        })

    # Risk puanı düşük olan araçlar üstte gösterilir
    uygun_araclar.sort(key=lambda x: x["risk_puani"])

    return uygun_araclar