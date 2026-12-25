FROM python:3.13-slim
WORKDIR /app

# Install dependencies first so that Docker can cache this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
EXPOSE 7860

# Serve with Gunicorn, a production WSGI server
CMD ["gunicorn", "--workers", "2", "--bind", "0.0.0.0:7860", "app:app"]
