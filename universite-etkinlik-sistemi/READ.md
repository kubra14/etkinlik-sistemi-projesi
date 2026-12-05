# 🎓 Üniversite Etkinlik Duyuru ve Kayıt Sistemi

Bu proje, üniversite bünyesindeki seminer, konferans, atölye ve kulüp etkinliklerinin merkezi olarak duyurulmasını, yönetilmesini ve öğrencilerin kontenjan dahilinde bu etkinliklere kayıt olabilmesini sağlayan web tabanlı bir uygulamadır.

---

## 🚀 Kullanılan Teknolojiler
* **Backend:** Python, Flask
* **Veritabanı:** SQLite3
* **Frontend:** HTML5, CSS3, Bootstrap 5.3.3, JavaScript
* **Güvenlik:** Werkzeug Security (`generate_password_hash`, `check_password_hash`)

---

## 👥 Kullanıcı Rolleri ve Yetkileri
* **Ziyaretçi:**
  * Etkinlikleri listeleyebilir, başlığa veya kategoriye göre filtreleyebilir.
  * Etkinlik detaylarını inceleyebilir.
* **Kayıtlı Kullanıcı (Öğrenci):**
  * Etkinliklere kontenjan dahilinde kayıt olabilir.
  * Kayıt olduğu etkinlikleri "Kayıtlarım" sayfasında yaklaşan/geçmiş olarak görebilir.
  * İstediği etkinliğe olan kaydını iptal edebilir.
* **Yönetici (Admin):**
  * Sisteme yeni etkinlik ekleyebilir.
  * Mevcut etkinlikleri düzenleyebilir ve silebilir.
  * İstatistik paneli üzerinden toplam kullanıcı, etkinlik ve kayıt verilerini takip edebilir.

---

## ⚙️ Kurulum ve Çalıştırma

1. **Projeyi indirin / klonlayın:**
   ```bash
   git clone [https://github.com/kullanici-adiniz/universite-etkinlik-sistemi.git](https://github.com/kullanici-adiniz/universite-etkinlik-sistemi.git)
   cd universite-etkinlik-sistemi