import pandas as pd
import psycopg2

url = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
df = pd.read_csv(url)
df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce').fillna(0)

conn = psycopg2.connect(
    host="localhost",
    port="5433",
    database="musteri_db",
    user="postgres",
    password="1234"
)
cur = conn.cursor()

cur.execute("""
    DROP TABLE IF EXISTS tahmin_sonuclari;
    DROP TABLE IF EXISTS musteriler;

    CREATE TABLE musteriler (
        musteri_id VARCHAR(20) PRIMARY KEY,
        cinsiyet VARCHAR(10),
        yasli_vatandas INT,
        abonelik_suresi_ay INT,
        sozlesme_turu VARCHAR(30),
        aylik_ucret NUMERIC(10, 2),
        toplam_ucret NUMERIC(10, 2),
        kayip_durumu VARCHAR(10)
    );

    CREATE TABLE tahmin_sonuclari (
        tahmin_id SERIAL PRIMARY KEY,
        musteri_id VARCHAR(20) REFERENCES musteriler(musteri_id),
        gercek_durum VARCHAR(10),
        tahmin_edilen_durum VARCHAR(10),
        kayip_olasiligi NUMERIC(5, 4),
        tahmin_tarihi TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
""")

for _, row in df.iterrows():
    cur.execute("""
        INSERT INTO musteriler (musteri_id, cinsiyet, yasli_vatandas, abonelik_suresi_ay, sozlesme_turu, aylik_ucret, toplam_ucret, kayip_durumu)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        row['customerID'], row['gender'], int(row['SeniorCitizen']),
        int(row['tenure']), row['Contract'], float(row['MonthlyCharges']),
        float(row['TotalCharges']), row['Churn']
    ))

conn.commit()
print(f"Başarılı! Toplam {len(df)} müşteri kaydı PostgreSQL veritabanına aktarıldı.")
cur.close()
conn.close()