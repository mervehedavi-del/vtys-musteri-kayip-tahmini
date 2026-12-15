from fastapi import FastAPI
from pydantic import BaseModel
import psycopg2
import joblib
import pandas as pd
from fastapi.responses import FileResponse

app = FastAPI(title="VTYS Müşteri Kayıp (Churn) Tahmin Sistemi")
model, model_sutunlari = joblib.load("churn_model.pkl")

def db_baglan():
    return psycopg2.connect(
        host="vtys-postgres",
        port="5432",
        database="musteri_db",
        user="postgres",
        password="1234"
    )

class YeniMusteri(BaseModel):
    musteri_id: str
    cinsiyet: str = "Male"
    yasli_vatandas: int = 0
    abonelik_suresi_ay: int = 2
    sozlesme_turu: str = "Month-to-month"
    aylik_ucret: float = 85.5
    toplam_ucret: float = 171.0

@app.get("/riskli-musteriler")
def riskli_musterileri_getir():
    conn = db_baglan()
    cur = conn.cursor()
    cur.execute("""
        SELECT m.musteri_id, m.sozlesme_turu, m.aylik_ucret, t.tahmin_edilen_durum, t.kayip_olasiligi
        FROM musteriler m
        JOIN tahmin_sonuclari t ON m.musteri_id = t.musteri_id
        ORDER BY t.kayip_olasiligi DESC
        LIMIT 10;
    """)
    satirlar = cur.fetchall()
    cur.close()
    conn.close()
    return [
        {
            "musteri_id": s[0],
            "sozlesme_turu": s[1],
            "aylik_ucret": float(s[2]),
            "tahmin": s[3],
            "kayip_olasiligi": float(s[4])
        }
        for s in satirlar
    ]

@app.post("/musteri-ekle-ve-tahmin-et")
def musteri_ekle_ve_tahmin_et(veri: YeniMusteri):
    df_yeni = pd.DataFrame([{
        "cinsiyet": veri.cinsiyet,
        "yasli_vatandas": veri.yasli_vatandas,
        "abonelik_suresi_ay": veri.abonelik_suresi_ay,
        "sozlesme_turu": veri.sozlesme_turu,
        "aylik_ucret": veri.aylik_ucret,
        "toplam_ucret": veri.toplam_ucret
    }])
    df_hazir = pd.get_dummies(df_yeni).reindex(columns=model_sutunlari, fill_value=0)
    olasilik = float(model.predict_proba(df_hazir)[0][1])
    tahmin = "Yes" if olasilik >= 0.5 else "No"

    conn = db_baglan()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO musteriler (musteri_id, cinsiyet, yasli_vatandas, abonelik_suresi_ay, sozlesme_turu, aylik_ucret, toplam_ucret, kayip_durumu)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (musteri_id) DO NOTHING;
    """, (veri.musteri_id, veri.cinsiyet, veri.yasli_vatandas, veri.abonelik_suresi_ay, veri.sozlesme_turu, veri.aylik_ucret, veri.toplam_ucret, tahmin))

    cur.execute("""
        INSERT INTO tahmin_sonuclari (musteri_id, gercek_durum, tahmin_edilen_durum, kayip_olasiligi)
        VALUES (%s, %s, %s, %s);
    """, (veri.musteri_id, "Bilinmiyor", tahmin, round(olasilik, 4)))

    conn.commit()
    cur.close()
    conn.close()

    return {
        "musteri_id": veri.musteri_id,
        "kayip_tahmini": tahmin,
        "kayip_olasiligi_yuzde": round(olasilik * 100, 2),
        "mesaj": "Müşteri ve yapay zeka tahmini PostgreSQL veritabanına kaydedildi."
    }
@app.get("/")
def ana_sayfa():
    return FileResponse("index.html")