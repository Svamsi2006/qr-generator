# Dockerized QR Code Generator

Flask web app that generates downloadable QR codes from text, URLs, or contact information.

## Run locally

```bash
pip install -r requirements.txt
python app.py
```

## Run with Docker

```bash
docker build -t qr-generator .
docker run -p 5000:5000 qr-generator
```
