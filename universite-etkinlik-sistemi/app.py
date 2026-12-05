from datetime import date, datetime
from functools import wraps
import os
import sqlite3
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = "gizli_anahtar_buraya"

DB_PATH = os.path.join(
    os.path.dirname(__file__), "database", "etkinlik_sistemi.db"
)


def get_db_connection():
  conn = sqlite3.connect(DB_PATH)
  conn.row_factory = sqlite3.Row
  conn.execute("PRAGMA foreign_keys = ON;")
  return conn


def login_required(f):

  @wraps(f)
  def decorated_function(*args, **kwargs):
    if "user_id" not in session:
      flash("Bu sayfayı görüntülemek için giriş yapmalısınız!", "warning")
      return redirect(url_for("giris"))
    return f(*args, **kwargs)

  return decorated_function


def admin_required(f):

  @wraps(f)
  def decorated_function(*args, **kwargs):
    if "user_id" not in session:
      flash("Lütfen önce giriş yapın.", "warning")
      return redirect(url_for("giris"))
    if session.get("rol") != "admin":
      flash("Bu sayfaya erişim yetkiniz yok! (Yalnızca Admin)", "danger")
      return redirect(url_for("ana_sayfa"))
    return f(*args, **kwargs)

  return decorated_function


@app.route("/")
def ana_sayfa():
  conn = get_db_connection()
  kategoriler = conn.execute("SELECT * FROM categories").fetchall()
  etkinlikler = conn.execute("""
        SELECT events.*, categories.ad AS kategori_adi
        FROM events
        JOIN categories ON events.kategori_id = categories.id
        ORDER BY events.tarih ASC
    """).fetchall()
  conn.close()
  return render_template(
      "index.html", kategoriler=kategoriler, etkinlikler=etkinlikler
  )


@app.route("/giris", methods=["GET", "POST"])
def giris():
  if "user_id" in session:
    return redirect(url_for("ana_sayfa"))

  if request.method == "POST":
    email = request.form.get("email", "").strip().lower()
    sifre = request.form.get("sifre", "").strip()

    if not email or not sifre:
      flash("Lütfen tüm alanları doldurun.", "danger")
      return render_template("giris.html")

    conn = get_db_connection()
    kullanici = conn.execute(
        "SELECT * FROM users WHERE email = ?", (email,)
    ).fetchone()
    conn.close()

    if kullanici and (
        check_password_hash(kullanici["sifre"], sifre)
        or kullanici["sifre"] == sifre
    ):
      session["user_id"] = kullanici["id"]
      session["ad_soyad"] = kullanici["ad_soyad"]
      session["email"] = kullanici["email"]
      session["rol"] = kullanici["rol"]

      flash(f"Hoş geldiniz, {kullanici['ad_soyad']}!", "success")
      return redirect(url_for("ana_sayfa"))
    else:
      flash("Hatalı e-posta veya şifre!", "danger")

  return render_template("giris.html")


@app.route("/kayit", methods=["GET", "POST"])
def kayit():
  if "user_id" in session:
    return redirect(url_for("ana_sayfa"))

  if request.method == "POST":
    ad_soyad = request.form.get("ad_soyad", "").strip()
    email = request.form.get("email", "").strip().lower()
    sifre = request.form.get("sifre", "").strip()
    sifre_tekrar = request.form.get("sifre_tekrar", "").strip()

    if not ad_soyad or not email or not sifre or not sifre_tekrar:
      flash("Lütfen tüm alanları doldurun!", "danger")
      return render_template("kayit.html")

    if sifre != sifre_tekrar:
      flash("Şifreler birbiriyle uyuşmuyor!", "danger")
      return render_template("kayit.html")

    if len(sifre) < 6:
      flash("Şifre en az 6 karakter olmalıdır!", "danger")
      return render_template("kayit.html")

    if "@" not in email or "." not in email:
      flash("Geçerli bir e-posta adresi giriniz!", "danger")
      return render_template("kayit.html")

    conn = get_db_connection()
    mevcut_hesap = conn.execute(
        "SELECT id FROM users WHERE email = ?", (email,)
    ).fetchone()

    if mevcut_hesap:
      conn.close()
      flash("Bu e-posta adresi ile zaten kayıtlı bir hesap var!", "warning")
      return render_template("kayit.html")

    hashed_sifre = generate_password_hash(sifre)
    rol = "ogrenci"

    conn.execute(
        "INSERT INTO users (ad_soyad, email, sifre, rol) VALUES (?, ?, ?, ?)",
        (ad_soyad, email, hashed_sifre, rol),
    )
    conn.commit()
    conn.close()

    flash("Kayıt başarılı! Giriş yapabilirsiniz.", "success")
    return redirect(url_for("giris"))

  return render_template("kayit.html")


@app.route("/cikis")
def cikis():
  session.clear()
  flash("Başarıyla çıkış yaptınız.", "info")
  return redirect(url_for("ana_sayfa"))


@app.route("/profil")
@login_required
def profil():
  user_id = session.get("user_id")
  conn = get_db_connection()
  kayitli_etkinlikler = conn.execute(
      """
        SELECT events.*, categories.ad AS kategori_adi, registrations.kayit_tarihi
        FROM registrations
        JOIN events ON registrations.event_id = events.id
        JOIN categories ON events.kategori_id = categories.id
        WHERE registrations.user_id = ?
        ORDER BY events.tarih ASC
    """,
      (user_id,),
  ).fetchall()
  conn.close()
  return render_template("profil.html", etkinlikler=kayitli_etkinlikler)


@app.route("/etkinlikler")
def etkinlikler():
  conn = get_db_connection()

  arama = request.args.get("q", "").strip()
  kategori_id = request.args.get("kategori", "")
  durum = request.args.get("durum", "hepsi")
  bugun = date.today().strftime("%Y-%m-%d")

  sorgu = """
        SELECT events.*, categories.ad AS kategori_adi
        FROM events
        JOIN categories ON events.kategori_id = categories.id
        WHERE 1=1
    """

  parametreler = []

  if arama:
    sorgu += " AND events.baslik LIKE ?"
    parametreler.append(f"%{arama}%")

  if kategori_id:
    sorgu += " AND events.kategori_id = ?"
    parametreler.append(kategori_id)

  if durum == "yaklasan":
    sorgu += " AND events.tarih >= ?"
    parametreler.append(bugun)
  elif durum == "gecmis":
    sorgu += " AND events.tarih < ?"
    parametreler.append(bugun)

  sorgu += " ORDER BY events.tarih ASC"

  tum_etkinlikler = conn.execute(sorgu, parametreler).fetchall()

  kategoriler = conn.execute("SELECT * FROM categories").fetchall()
  conn.close()

  return render_template(
      "etkinlikler.html",
      etkinlikler=tum_etkinlikler,
      kategoriler=kategoriler,
      secili_arama=arama,
      secili_kategori=kategori_id,
      secili_durum=durum,
  )


@app.route("/admin/panel")
@login_required
def admin_panel():
  if session.get("rol") != "admin":
    flash("Bu sayfaya yalnızca yöneticiler erişebilir!", "danger")
    return redirect(url_for("ana_sayfa"))

  conn = get_db_connection()

  toplam_kullanici = conn.execute(
      "SELECT COUNT(*) FROM users"
  ).fetchone()[0]

  toplam_etkinlik = conn.execute(
      "SELECT COUNT(*) FROM events"
  ).fetchone()[0]

  toplam_kayit = conn.execute(
      "SELECT COUNT(*) FROM registrations"
  ).fetchone()[0]

  populer_etkinlik = conn.execute("""
        SELECT events.baslik, COUNT(registrations.id) as kayit_sayisi
        FROM events
        LEFT JOIN registrations ON events.id = registrations.event_id
        GROUP BY events.id
        ORDER BY kayit_sayisi DESC
        LIMIT 1
    """).fetchone()

  conn.close()

  return render_template(
      "admin_panel.html",
      toplam_kullanici=toplam_kullanici,
      toplam_etkinlik=toplam_etkinlik,
      toplam_kayit=toplam_kayit,
      populer_etkinlik=populer_etkinlik,
  )


@app.route("/etkinlik-detay/<int:id>")
def etkinlik_detay(id):
  conn = get_db_connection()

  etkinlik = conn.execute(
      """
        SELECT events.*, categories.ad AS kategori_adi
        FROM events
        JOIN categories ON events.kategori_id = categories.id
        WHERE events.id = ?
    """,
      (id,),
  ).fetchone()

  if not etkinlik:
    conn.close()
    flash("Etkinlik bulunamadı!", "warning")
    return redirect(url_for("etkinlikler"))

  kayit_sayisi_data = conn.execute(
      "SELECT COUNT(*) AS toplam FROM registrations WHERE event_id = ?", (id,)
  ).fetchone()

  kayit_sayisi = kayit_sayisi_data["toplam"] if kayit_sayisi_data else 0

  toplam_kontenjan = etkinlik["kontenjan"] if "kontenjan" in etkinlik.keys() else 50

  kalan_kontenjan = max(0, toplam_kontenjan - kayit_sayisi)

  kontenjan_dolu = kalan_kontenjan <= 0

  bugun = date.today().strftime("%Y-%m-%d")
  gecmis_mi = etkinlik["tarih"] < bugun

  kayitli_mi = False

  if "user_id" in session:
    kayit_kontrol = conn.execute(
        "SELECT id FROM registrations WHERE user_id = ? AND event_id = ?",
        (session["user_id"], id),
    ).fetchone()

    if kayit_kontrol:
      kayitli_mi = True

  conn.close()

  return render_template(
      "etkinlik_detay.html",
      etkinlik=etkinlik,
      kayitli_mi=kayitli_mi,
      kayit_sayisi=kayit_sayisi,
      kalan_kontenjan=kalan_kontenjan,
      kontenjan_dolu=kontenjan_dolu,
      gecmis_mi=gecmis_mi,
  )


@app.route("/etkinlige-katil/<int:etkinlik_id>", methods=["POST"])
@login_required
def etkinlige_katil(etkinlik_id):
  kullanici_id = session.get("user_id")
  conn = get_db_connection()

  etkinlik = conn.execute(
      "SELECT * FROM events WHERE id = ?", (etkinlik_id,)
  ).fetchone()

  if not etkinlik:
    conn.close()
    flash("Etkinlik bulunamadı!", "danger")
    return redirect(url_for("etkinlikler"))

  bugun = date.today().strftime("%Y-%m-%d")

  if etkinlik["tarih"] < bugun:
    conn.close()
    flash("Geçmiş tarihli etkinliklere kayıt olunamaz!", "danger")
    return redirect(url_for("etkinlik_detay", id=etkinlik_id))

  kayit_sayisi = conn.execute(
      "SELECT COUNT(*) AS toplam FROM registrations WHERE event_id = ?",
      (etkinlik_id,),
  ).fetchone()["toplam"]

  kontenjan_siniri = etkinlik["kontenjan"] if "kontenjan" in etkinlik.keys() else 50

  if kayit_sayisi >= kontenjan_siniri:
    conn.close()
    flash("Üzgünüz, etkinlik kontenjanı dolmuştur!", "warning")
    return redirect(url_for("etkinlik_detay", id=etkinlik_id))

  mevcut_kayit = conn.execute(
      "SELECT id FROM registrations WHERE user_id = ? AND event_id = ?",
      (kullanici_id, etkinlik_id),
  ).fetchone()

  if mevcut_kayit:
    conn.close()
    flash("Bu etkinliğe zaten kayıt yaptırdınız!", "warning")
    return redirect(url_for("etkinlik_detay", id=etkinlik_id))

  kayit_tarihi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  conn.execute(
        "INSERT INTO registrations (user_id, event_id, kayit_tarihi) VALUES (?, ?, ?)",
        (kullanici_id, etkinlik_id, kayit_tarihi),
    )

  conn.commit()
  conn.close()

  flash("Etkinliğe kaydınız başarıyla tamamlandı!", "success")
  return redirect(url_for("etkinlik_detay", id=etkinlik_id))


@app.route("/etkinlik-kayit-iptal/<int:etkinlik_id>", methods=["POST"])
@login_required
def etkinlik_kayit_iptal(etkinlik_id):
  user_id = session.get("user_id")
  conn = get_db_connection()

  conn.execute(
      "DELETE FROM registrations WHERE user_id = ? AND event_id = ?",
      (user_id, etkinlik_id),
  )

  conn.commit()
  conn.close()

  flash("Etkinlik kaydınız başarıyla iptal edildi.", "info")
  return redirect(request.referrer or url_for("profil"))


@app.route("/etkinlik-ekle", methods=["GET", "POST"])
@admin_required
def etkinlik_ekle():
  conn = get_db_connection()

  if request.method == "POST":
    baslik = request.form.get("baslik", "").strip()
    kategori_id = request.form.get("kategori_id", "").strip()
    tarih = request.form.get("tarih", "").strip()
    saat = request.form.get("saat", "").strip()
    konum = request.form.get("konum", "").strip()
    kontenjan = request.form.get("kontenjan", "").strip()
    aciklama = request.form.get("aciklama", "").strip()

    if not baslik or not kategori_id or not tarih or not saat or not konum:
      flash("Lütfen zorunlu alanları (*) doldurunuz!", "danger")

    elif kontenjan and (not kontenjan.isdigit() or int(kontenjan) <= 0):
      flash("Kontenjan pozitif bir tam sayı olmalıdır!", "danger")

    else:
      conn.execute(
          """
                INSERT INTO events (baslik, kategori_id, tarih, saat, konum, kontenjan, aciklama)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
          (
              baslik,
              int(kategori_id),
              tarih,
              saat,
              konum,
              int(kontenjan) if kontenjan else 0,
              aciklama,
          ),
      )

      conn.commit()
      conn.close()

      flash("Yeni etkinlik başarıyla oluşturuldu!", "success")
      return redirect(url_for("etkinlikler"))

  kategoriler = conn.execute("SELECT * FROM categories").fetchall()
  conn.close()

  return render_template(
      "etkinlik_ekle.html",
      kategoriler=kategoriler
  )


@app.route("/etkinlik-duzenle/<int:id>", methods=["GET", "POST"])
@login_required
def etkinlik_duzenle(id):
  if session.get("rol") != "admin":
    flash("Bu sayfaya erişim yetkiniz yok!", "danger")
    return redirect(url_for("ana_sayfa"))

  conn = get_db_connection()

  etkinlik = conn.execute(
      "SELECT * FROM events WHERE id = ?", (id,)
  ).fetchone()

  kategoriler = conn.execute(
      "SELECT * FROM categories"
  ).fetchall()

  if etkinlik is None:
    conn.close()
    flash("Etkinlik bulunamadı!", "warning")
    return redirect(url_for("ana_sayfa"))

  if request.method == "POST":
    baslik = request.form.get("baslik")
    aciklama = request.form.get("aciklama")
    tarih = request.form.get("tarih")
    saat = request.form.get("saat")
    konum = request.form.get("konum")
    kontenjan = request.form.get("kontenjan")
    kategori_id = request.form.get("kategori_id")

    if (
        not baslik
        or not tarih
        or not saat
        or not konum
        or not kontenjan
        or not kategori_id
    ):
      flash("Lütfen zorunlu alanların tamamını doldurun!", "warning")

    else:
      conn.execute(
          """
                UPDATE events
                SET baslik = ?, aciklama = ?, tarih = ?, saat = ?, konum = ?, kontenjan = ?, kategori_id = ?
                WHERE id = ?
            """,
          (
              baslik,
              aciklama,
              tarih,
              saat,
              konum,
              int(kontenjan),
              int(kategori_id),
              id,
          ),
      )

      conn.commit()
      conn.close()

      flash("Etkinlik başarıyla güncellendi!", "success")
      return redirect(url_for("etkinlik_detay", id=id))

  conn.close()

  return render_template(
      "etkinlik_duzenle.html",
      etkinlik=etkinlik,
      kategoriler=kategoriler
  )


@app.route("/etkinlik-sil/<int:id>", methods=["POST"])
@login_required
def etkinlik_sil(id):
  if session.get("rol") != "admin":
    flash("Bu işlemi yapmaya yetkiniz yok!", "danger")
    return redirect(url_for("ana_sayfa"))

  conn = get_db_connection()

  conn.execute(
      "DELETE FROM registrations WHERE event_id = ?", (id,)
  )

  conn.execute(
      "DELETE FROM events WHERE id = ?", (id,)
  )

  conn.commit()
  conn.close()

  flash("Etkinlik ve ilgili tüm kayıtlar başarıyla silindi!", "success")
  return redirect(url_for("ana_sayfa"))


@app.route("/kayitlarim")
@login_required
def kayitlarim():
  user_id = session.get("user_id")
  conn = get_db_connection()

  etkinlikler = conn.execute(
      """
        SELECT events.*, categories.ad AS kategori_adi, registrations.kayit_tarihi
        FROM registrations
        JOIN events ON registrations.event_id = events.id
        JOIN categories ON events.kategori_id = categories.id
        WHERE registrations.user_id = ?
        ORDER BY events.tarih ASC
    """,
      (user_id,),
  ).fetchall()

  conn.close()

  bugun = date.today().strftime("%Y-%m-%d")

  yaklasan_etkinlikler = [e for e in etkinlikler if e["tarih"] >= bugun]
  gecmis_etkinlikler = [e for e in etkinlikler if e["tarih"] < bugun]

  return render_template(
      "kayitlarim.html",
      yaklasan_etkinlikler=yaklasan_etkinlikler,
      gecmis_etkinlikler=gecmis_etkinlikler,
  )


if __name__ == "__main__":
  app.run(debug=True)