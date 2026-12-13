import pandas as pd
import psycopg2
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

# 1. PostgreSQL veritabanından müşteri verilerini çek
conn = psycopg2.connect(
    host="localhost",
    port="5433",
    database="musteri_db",
    user="postgres",
    password="1234"
)
df = pd.read_sql("SELECT * FROM musteriler", conn)

# 2. Veriyi makine öğrenmesi için hazırla
df_model = pd.get_dummies(df.drop(columns=['musteri_id', 'kayip_durumu']), drop_first=True)
X = df_model
y = df['kayip_durumu'].map({'Yes': 1, 'No': 0})

X_train, X_test, y_train, y_test, id_train, id_test = train_test_split(
    X, y, df['musteri_id'], test_size=0.2, random_state=42
)

# 3. Random Forest modelini eğit
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Doğruluk ve diğer performans metriklerini hesapla
tahminler = model.predict(X_test)
olasiliklar = model.predict_proba(X_test)[:, 1]

dogruluk = accuracy_score(y_test, tahminler)
kesinlik = precision_score(y_test, tahminler)
duyarlilik = recall_score(y_test, tahminler)
f1 = f1_score(y_test, tahminler)

joblib.dump((model, list(X.columns)), "churn_model.pkl")

# 4. Tahmin sonuçlarını PostgreSQL'deki 'tahmin_sonuclari' tablosuna yaz
cur = conn.cursor()
cur.execute("TRUNCATE TABLE tahmin_sonuclari RESTART IDENTITY;")

for m_id, gercek, tahmin, olasilik in zip(id_test, y_test, tahminler, olasiliklar):
    cur.execute("""
        INSERT INTO tahmin_sonuclari (musteri_id, gercek_durum, tahmin_edilen_durum, kayip_olasiligi)
        VALUES (%s, %s, %s, %s)
    """, (
        m_id,
        'Yes' if gercek == 1 else 'No',
        'Yes' if tahmin == 1 else 'No',
        round(float(olasilik), 4)
    ))

conn.commit()
print("==========================================")
print(f"Accuracy (Doğruluk)  : %{dogruluk*100:.2f}")
print(f"Precision (Kesinlik) : %{kesinlik*100:.2f}")
print(f"Recall (Duyarlılık)  : %{duyarlilik*100:.2f}")
print(f"F1-Score             : %{f1*100:.2f}")
print("==========================================")
print(f"Toplam {len(id_test)} test tahmini 'tahmin_sonuclari' tablosuna kaydedildi.")
cur.close()
conn.close()