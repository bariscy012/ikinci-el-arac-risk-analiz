
from datetime import datetime


def risk_puani_hesapla(arac, ekspertiz_kayitlari, bakim_kayitlari):
    """
    Arac bilgilerine gore 0-100 arasinda on risk puani hesaplar.
    Puan yukseldikce risk seviyesi yukselir.
    """

    puan = 0
    nedenler = []
    oneriler = []

    # 1. Kilometre degerlendirmesi
    kilometre = arac["kilometre"]

    if kilometre > 150000:
        puan += 15
        nedenler.append("Kilometre 150.000'in üzerinde.")
        oneriler.append("Motor ve yürüyen aksam kontrol edilmeli.")
    elif kilometre > 100000:
        puan += 10
        nedenler.append("Kilometre 100.000'in üzerinde.")
    elif kilometre > 50000:
        puan += 5
        nedenler.append("Kilometre 50.000'in üzerinde.")

    # 2. Arac yasi degerlendirmesi
    arac_yasi = datetime.now().year - arac["yil"]

    if arac_yasi > 10:
        puan += 10
        nedenler.append("Araç 10 yaşından büyük.")
        oneriler.append("Yaşa bağlı parça yıpranmaları kontrol edilmeli.")
    elif arac_yasi > 5:
        puan += 5
        nedenler.append("Araç 5 yaşından büyük.")

    # 3. Ekspertiz degerlendirmesi
    if not ekspertiz_kayitlari:
        puan += 15
        nedenler.append("Ekspertiz kaydı bulunmuyor.")
        oneriler.append("Satın almadan önce bağımsız ekspertiz yaptırılmalı.")

    else:
        son_ekspertiz = ekspertiz_kayitlari[0]
        hasar = (son_ekspertiz["hasar_durumu"] or "").lower()

        if hasar == "hafif hasarlı":
            puan += 8
            nedenler.append("Ekspertiz kaydında hafif hasar belirtilmiş.")

        elif hasar == "orta hasarlı":
            puan += 18
            nedenler.append("Ekspertiz kaydında orta hasar belirtilmiş.")
            oneriler.append("Hasarın kapsamı ve onarım kalitesi incelenmeli.")

        elif hasar == "ağır hasarlı":
            puan += 30
            nedenler.append("Ekspertiz kaydında ağır hasar belirtilmiş.")
            oneriler.append("Araç uzman tarafından ayrıntılı incelenmeli.")

        elif hasar == "bilinmiyor":
            puan += 12
            nedenler.append("Hasar durumu bilinmiyor.")

        # Degisen parca kontrolu
        degisen = son_ekspertiz["degisen_parca"]

        if degisen and degisen.lower() not in ["bilinmiyor", "yok"]:
            puan += 5
            nedenler.append("Değişen parça bilgisi mevcut.")
            oneriler.append("Değişen parçaların neden değiştiği araştırılmalı.")

        # Boya kontrolu
        boya = son_ekspertiz["boya_durumu"]

        if boya and boya.lower() not in ["yok", "orijinal", "bilinmiyor"]:
            puan += 3
            nedenler.append("Araçta boya kaydı belirtilmiş.")

        # Bilgi dogrulama kontrolu
        if not son_ekspertiz["dogrulandi"]:
            puan += 10
            nedenler.append("Ekspertiz bilgileri doğrulanmamış.")
            oneriler.append("Ekspertiz bilgileri belgeyle doğrulanmalı.")

    # 4. Bakim gecmisi degerlendirmesi
    if not bakim_kayitlari:
        puan += 10
        nedenler.append("Bakım geçmişi bulunmuyor.")
        oneriler.append("Bakım faturaları ve servis geçmişi istenmeli.")

    elif len(bakim_kayitlari) >= 3:
        puan -= 5
        nedenler.append("Birden fazla bakım kaydı mevcut.")

    else:
        nedenler.append("Bakım geçmişinde kayıtlar mevcut.")

    # Puan 0 ile 100 arasinda tutulur
    puan = max(0, min(100, puan))

    # Risk seviyesi
    if puan <= 20:
        seviye = "Düşük Risk"
    elif puan <= 45:
        seviye = "Orta Risk"
    elif puan <= 70:
        seviye = "Yüksek Risk"
    else:
        seviye = "Çok Yüksek Risk"

    if not oneriler:
        oneriler.append("Satın alma öncesinde genel araç kontrolleri yapılmalı.")

    return {
        "puan": puan,
        "seviye": seviye,
        "nedenler": nedenler,
        "oneriler": oneriler
    }
