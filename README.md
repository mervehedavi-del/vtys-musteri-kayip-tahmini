# VTYS Müşteri Kayıp (Churn) Tahmin Sistemi

## Proje Açıklaması
Bu proje, PostgreSQL veritabanı ve Random Forest makine öğrenmesi algoritması kullanılarak müşteri kaybı (Churn) tahmini yapmak amacıyla geliştirilmiştir.

Sistem, müşteri verilerini analiz ederek kayıp riski yüksek müşterileri belirler ve tahmin sonuçlarını veritabanında saklar.

## Kullanılan Teknolojiler
- Python
- PostgreSQL
- FastAPI
- Pandas
- Scikit-learn (Random Forest)
- HTML, CSS, JavaScript
- Docker

## Sistem Mimarisi ve Veri Akışı

```text
Kullanıcı
   |
   v
Web Arayüzü (HTML/CSS/JavaScript)
   |
   v
FastAPI (Python)
   |
   v
Random Forest Modeli
   |
   v
PostgreSQL Veritabanı
   |
   v
Tahmin Sonuçları
```

## Proje Dosyaları
- `1_veri_yukle.py`: Veri setini veritabanına yükler.
- `2_model_egit.py`: Makine öğrenmesi modelini eğitir.
- `3_api.py`: API ve web arayüzünü çalıştırır.
- `index.html`: Kullanıcı arayüzü.
- `Dockerfile`: Uygulamanın Docker yapılandırması.

## Demo Videosu
[YouTube Proje Tanıtım ve Demo Videosu](https://youtu.be/Ks4k63bSeqk)

## Medium Yazısı
[PostgreSQL ve Random Forest ile Müşteri Kayıp Tahmini](https://medium.com/@mervehedavi/postgresql-ve-random-forest-ile-müşteri-kayip-churn-tahmini-uçtan-uca-bir-sistem-5a5118cd07d1)
