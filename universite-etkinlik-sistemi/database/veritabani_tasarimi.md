# Veritabanı Tasarımı

## 1. Users Tablosu

| Alan | Veri Tipi | Açıklama |
|---|---|---|
| id | INTEGER | Kullanıcının benzersiz numarası |
| ad_soyad | TEXT | Kullanıcının adı ve soyadı |
| email | TEXT | Kullanıcının e-posta adresi |
| sifre | TEXT | Kullanıcının şifresi |
| rol | TEXT | Kullanıcının sistemdeki rolü |

Primary Key: id


## 2. Categories Tablosu

| Alan | Veri Tipi | Açıklama |
|---|---|---|
| id | INTEGER | Kategorinin benzersiz numarası |
| ad | TEXT | Kategori adı |

Primary Key: id


## 3. Events Tablosu

| Alan | Veri Tipi | Açıklama |
|---|---|---|
| id | INTEGER | Etkinliğin benzersiz numarası |
| baslik | TEXT | Etkinlik başlığı |
| aciklama | TEXT | Etkinlik açıklaması |
| tarih | TEXT | Etkinlik tarihi |
| saat | TEXT | Etkinlik saati |
| yer | TEXT | Etkinlik yeri |
| kategori_id | INTEGER | Etkinliğin kategori numarası |

Primary Key: id
Foreign Key: kategori_id → categories.id


## 4. Registrations Tablosu

| Alan | Veri Tipi | Açıklama |
|---|---|---|
| id | INTEGER | Kaydın benzersiz numarası |
| user_id | INTEGER | Kayıt olan kullanıcının numarası |
| event_id | INTEGER | Kayıt olunan etkinliğin numarası |
| kayit_tarihi | TEXT | Etkinliğe kayıt tarihi |

Primary Key: id
Foreign Key: user_id → users.id
Foreign Key: event_id → events.id