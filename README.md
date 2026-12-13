# VTYS Müşteri Kayıp (Churn) Tahmin Sistemi

Bu proje, **PostgreSQL** ilişkisel veritabanı yönetim sistemi ile **Random Forest** makine öğrenmesi algoritmasının çift yönlü entegrasyonunu gerçekleştiren uçtan uca bir karar destek sistemidir.

## Sistem Mimarisi ve Veri Akışı

```text
+-------------------+       1. ETL (Veri Yükleme)       +-------------------------+
|  IBM Telco Churn  | --------------------------------> |   PostgreSQL (Docker)   |
|  Veri Seti (CSV)  |        (1_veri_yukle.py)          |  - musteriler           |
+-------------------+                                   |  - tahmin_sonuclari     |
                                                        +-------------------------+
                                                           |                   ^
                                   2. SQL SELECT           |                   | 3. SQL INSERT
                                   (Eğitim Verisi)         v                   | (Tahmin Sonuçları)
+-------------------+       4. REST API (HTTP/JSON)     +-------------------------+
|   Swagger UI /    | <-------------------------------> |   Python ML & FastAPI   |
|  İstemci Tarayıcı |      ([http://127.0.0.1:8000](http://127.0.0.1:8000))      |  - Random Forest Model  |
+-------------------+                                   |  - 2_model_egit.py      |
                                                        |  - 3_api.py             |
                                                        +-------------------------+