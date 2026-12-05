import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'etkinlik_sistemi.db')

def veritabanini_olustur():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("PRAGMA foreign_keys = ON;")

   
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ad_soyad TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        sifre TEXT NOT NULL,
        rol TEXT NOT NULL
    );
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ad TEXT NOT NULL UNIQUE
    );
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        baslik TEXT NOT NULL,
        aciklama TEXT,
        tarih TEXT NOT NULL,
        saat TEXT NOT NULL,
        yer TEXT NOT NULL,
        kontenjan INTEGER DEFAULT 50,
        kategori_id INTEGER NOT NULL,
        FOREIGN KEY (kategori_id) REFERENCES categories(id) ON DELETE CASCADE
    );
    """)

    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS registrations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        event_id INTEGER NOT NULL,
        kayit_tarihi TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (event_id) REFERENCES events(id) ON DELETE CASCADE
    );
    """)

    
    kategoriler = [
        ('Yazılım & Teknoloji',),
        ('Kariyer & Girişimcilik',),
        ('Kültür & Sanat',),
        ('Spor',)
    ]
    cursor.executemany("INSERT OR IGNORE INTO categories (ad) VALUES (?);", kategoriler)
   
    kullanicilar = [
        ('Admin Kullanıcı', 'admin@universite.edu.tr', 'admin123', 'admin'),
        ('Ayşe Yılmaz', 'ayse@ogr.universite.edu.tr', '123456', 'ogrenci')
    ]
    cursor.executemany("INSERT OR IGNORE INTO users (ad_soyad, email, sifre, rol) VALUES (?, ?, ?, ?);", kullanicilar)

    etkinlikler = [
        ('Yapay Zeka Zirvesi 2026', 'Yapay zeka ve gelecek trendleri üzerine paneller.', '2026-10-15', '14:00', 'Merkez Konferans Salonu', 1),
        ('CV Hazırlama ve Mülakat Teknikleri', 'Kariyer merkezi uzmanları ile uygulamalı atölye.', '2026-10-20', '13:30', 'İşletme Fakültesi Amfi 2', 2),
        ('Klasik Müzik Dinletisi', 'Üniversite orkestrasından güz konseri.', '2026-11-05', '19:00', 'Kültür Merkezi Salon A', 3)
    ]
    cursor.executemany("INSERT OR IGNORE INTO events (baslik, aciklama, tarih, saat, yer, kategori_id) VALUES (?, ?, ?, ?, ?, ?);", etkinlikler)

    kayitlar = [
        (2, 1, '2026-09-01 10:00:00')
    ]
    cursor.executemany("INSERT OR IGNORE INTO registrations (user_id, event_id, kayit_tarihi) VALUES (?, ?, ?);", kayitlar)

    conn.commit()
    conn.close()
    print("Veritabanı, tablolar ve örnek veriler başarıyla hazırlandı!")

if __name__ == '__main__':
    veritabanini_olustur()