FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY 2_model_egit.py .
COPY 3_api.py .
COPY index.html .
COPY churn_model.pkl .

EXPOSE 8000

CMD ["uvicorn", "3_api:app", "--host", "0.0.0.0", "--port", "8000"]