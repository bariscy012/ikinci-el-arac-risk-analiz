
from pathlib import Path
from functools import lru_cache
from statistics import mean, median

import pandas as pd


@lru_cache(maxsize=1)
def veri_setini_yukle():

    dosya = Path(__file__).with_name("turkey_used_cars.csv")

    df = pd.read_csv(dosya, encoding="utf-8")

    gerekli_sutunlar = ["brand", "model", "year", "km", "price"]

    df = df.dropna(subset=gerekli_sutunlar)

    for sutun in ["year", "km", "price"]:
        df[sutun] = pd.to_numeric(df[sutun], errors="coerce")

    df = df.dropna(subset=["year", "km", "price"])
    df = df[df["price"] > 0]

    df["brand"] = df["brand"].astype(str).str.strip().str.lower()
    df["model"] = df["model"].astype(str).str.strip().str.lower()

    return df


def piyasa_analizi_yap(secilen_arac):

    secilen_arac = dict(secilen_arac)

    df = veri_setini_yukle()

    marka = str(
        secilen_arac.get("marka", secilen_arac.get("brand", ""))
    ).strip().lower()

    model = str(secilen_arac.get("model", "")).strip().lower()

    yil = int(secilen_arac.get("yil", secilen_arac.get("year", 0)))

    kilometre = int(
        secilen_arac.get("kilometre", secilen_arac.get("km", 0))
    )

    secilen_fiyat = float(
        secilen_arac.get("fiyat", secilen_arac.get("price", 0))
    )

    benzerler = df[
        (df["brand"] == marka) &
        (df["model"] == model) &
        (abs(df["year"] - yil) <= 2) &
        (abs(df["km"] - kilometre) <= 50000)
    ]

    if benzerler.empty:
        return {
            "durum": "Yetersiz Veri",
            "ortalama": None,
            "medyan": None,
            "minimum": None,
            "maksimum": None,
            "ilan_sayisi": 0,
            "fiyat_farki": None,
            "veri_tarihi": "Aralık 2025"
        }

    fiyatlar = benzerler["price"].tolist()

    ortalama = mean(fiyatlar)
    medyan_deger = median(fiyatlar)

    fark = secilen_fiyat - medyan_deger

    if secilen_fiyat < min(fiyatlar):
        durum = "Emsal İlanların Altında"
    elif secilen_fiyat > max(fiyatlar):
        durum = "Emsal İlanların Üzerinde"
    else:
        durum = "Emsal İlanların Aralığında"

    return {
        "durum": durum,
        "ortalama": ortalama,
        "medyan": medyan_deger,
        "minimum": min(fiyatlar),
        "maksimum": max(fiyatlar),
        "ilan_sayisi": len(fiyatlar),
        "fiyat_farki": fark,
        "veri_tarihi": "Aralık 2025"
    }
