
import sqlite3
from pathlib import Path

# Veritabani dosyasinin yolu
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "araclar.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def baglanti_olustur():
    """Veritabanina baglanti olusturur."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def arac_ekle(marka, model, yil, kilometre,
              yakit_turu, vites_turu, motor_hacmi,
              fiyat, aciklama=""):

    """Yeni arac kaydi ekler."""

    conn = baglanti_olustur()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO araclar (
                marka, model, yil, kilometre,
                yakit_turu, vites_turu, motor_hacmi,
                fiyat, aciklama
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            marka, model, yil, kilometre,
            yakit_turu, vites_turu, motor_hacmi,
            fiyat, aciklama
        ))

        arac_id = cursor.lastrowid
        conn.commit()

        return arac_id

    finally:
        conn.close()


def araclari_getir():
    """Kayitli araclarin tamamini getirir."""

    conn = baglanti_olustur()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM araclar
            ORDER BY id DESC
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        conn.close()


def arac_sil(arac_id):
    """Araci ve ona bagli kayitlari siler."""

    conn = baglanti_olustur()

    try:
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM ekspertiz WHERE arac_id = ?",
            (arac_id,)
        )

        cursor.execute(
            "DELETE FROM bakimlar WHERE arac_id = ?",
            (arac_id,)
        )

        cursor.execute(
            "DELETE FROM araclar WHERE id = ?",
            (arac_id,)
        )

        silinen_kayit = cursor.rowcount
        conn.commit()

        return silinen_kayit > 0

    finally:
        conn.close()


def ekspertiz_ekle(arac_id, hasar_durumu, degisen_parca,
                   boya_durumu, ekspertiz_notu, dogrulandi):

    conn = baglanti_olustur()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO ekspertiz (
                arac_id, hasar_durumu, degisen_parca,
                boya_durumu, ekspertiz_notu, dogrulandi
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            arac_id, hasar_durumu, degisen_parca,
            boya_durumu, ekspertiz_notu, int(dogrulandi)
        ))

        conn.commit()
        return cursor.lastrowid

    finally:
        conn.close()


def ekspertizleri_getir(arac_id):

    conn = baglanti_olustur()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM ekspertiz
            WHERE arac_id = ?
            ORDER BY id DESC
        """, (arac_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        conn.close()


def bakim_ekle(arac_id, bakim_tarihi, bakim_aciklamasi, maliyet):

    conn = baglanti_olustur()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO bakimlar (
                arac_id, bakim_tarihi, bakim_aciklamasi, maliyet
            )
            VALUES (?, ?, ?, ?)
        """, (
            arac_id, bakim_tarihi, bakim_aciklamasi, maliyet
        ))

        conn.commit()
        return cursor.lastrowid

    finally:
        conn.close()


def bakimlari_getir(arac_id):

    conn = baglanti_olustur()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM bakimlar
            WHERE arac_id = ?
            ORDER BY bakim_tarihi DESC
        """, (arac_id,))

        return [dict(row) for row in cursor.fetchall()]

    finally:
        conn.close()
def tum_araclari_temizle():
    """Tum araclari ve bagli kayitlarini temizler."""

    conn = baglanti_olustur()

    try:
        cursor = conn.cursor()

        cursor.execute("DELETE FROM ekspertiz")
        cursor.execute("DELETE FROM bakimlar")
        cursor.execute("DELETE FROM araclar")

        conn.commit()

        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

def veritabani_olustur():
    conn = baglanti_olustur()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS araclar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            marka TEXT,
            model TEXT,
            yil INTEGER,
            kilometre INTEGER,
            yakit_turu TEXT,
            vites_turu TEXT,
            motor_hacmi REAL,
            fiyat REAL,
            aciklama TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ekspertiz (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            arac_id INTEGER,
            hasar_durumu TEXT,
            degisen_parca TEXT,
            boya_durumu TEXT,
            ekspertiz_notu TEXT,
            dogrulandi INTEGER,
            FOREIGN KEY (arac_id) REFERENCES araclar(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bakimlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            arac_id INTEGER,
            bakim_tarihi TEXT,
            bakim_aciklamasi TEXT,
            maliyet REAL,
            FOREIGN KEY (arac_id) REFERENCES araclar(id)
        )
    """)

    conn.commit()
    conn.close()


veritabani_olustur()
