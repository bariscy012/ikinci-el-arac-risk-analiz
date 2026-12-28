
import sqlite3
from pathlib import Path

# Veritabani dosyasinin konumu
BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "database"
DB_PATH = DB_DIR / "araclar.db"


def veritabani_olustur():
    DB_DIR.mkdir(exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Araclar tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS araclar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            marka TEXT NOT NULL,
            model TEXT NOT NULL,
            yil INTEGER NOT NULL,
            kilometre INTEGER NOT NULL,
            yakit_turu TEXT NOT NULL,
            vites_turu TEXT NOT NULL,
            motor_hacmi REAL,
            fiyat REAL NOT NULL,
            aciklama TEXT,
            kayit_tarihi TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Ekspertiz tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ekspertiz (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            arac_id INTEGER NOT NULL,
            hasar_durumu TEXT,
            degisen_parca TEXT,
            boya_durumu TEXT,
            ekspertiz_notu TEXT,
            dogrulandi INTEGER DEFAULT 0,
            FOREIGN KEY (arac_id) REFERENCES araclar(id)
        )
    """)

    # Bakim tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bakimlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            arac_id INTEGER NOT NULL,
            bakim_tarihi TEXT,
            bakim_aciklamasi TEXT,
            maliyet REAL DEFAULT 0,
            FOREIGN KEY (arac_id) REFERENCES araclar(id)
        )
    """)

    conn.commit()
    conn.close()

    print("Veritabani basariyla olusturuldu!")
    print("Araclar, ekspertiz ve bakim tablolari hazir.")


if __name__ == "__main__":
    veritabani_olustur()
