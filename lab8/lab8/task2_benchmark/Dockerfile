# Dockerfile — контейнер для бенчмарка: Python + s3fs + goofys
FROM python:3.11-slim

# s3fs — монтирование S3 через FUSE, curl — скачать goofys и проверять MinIO
RUN apt-get update \
    && apt-get install -y --no-install-recommends s3fs fuse curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# goofys — готовый бинарник с GitHub (для Linux x86_64)
RUN curl -fsSL -o /usr/local/bin/goofys \
        https://github.com/kahing/goofys/releases/download/v0.24.0/goofys \
    && chmod +x /usr/local/bin/goofys

# boto3 — работа с S3 из Python, matplotlib — графики
RUN pip install --no-cache-dir boto3 matplotlib

WORKDIR /bench
