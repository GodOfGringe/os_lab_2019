#!/bin/bash
# run.sh — выполняется внутри контейнера bench:
# создаёт bucket, монтирует его через s3fs и goofys, запускает бенчмарк
set -e  # остановиться при первой же ошибке

echo "== Создаём bucket $S3_BUCKET"
python3 -m benchmark.native_s3

echo "== Монтируем s3fs в /mnt/s3fs"
mkdir -p /mnt/s3fs /mnt/goofys
echo "$AWS_ACCESS_KEY_ID:$AWS_SECRET_ACCESS_KEY" > /etc/passwd-s3fs
chmod 600 /etc/passwd-s3fs
s3fs $S3_BUCKET /mnt/s3fs \
    -o passwd_file=/etc/passwd-s3fs \
    -o url=$S3_ENDPOINT \
    -o use_path_request_style

echo "== Монтируем goofys в /mnt/goofys (ключи берёт из переменных AWS_*)"
goofys --endpoint $S3_ENDPOINT $S3_BUCKET /mnt/goofys

mount | grep -E 's3fs|goofys'

echo "== Запускаем бенчмарк"
python3 -m benchmark.main

echo "== Размонтируем"
umount /mnt/s3fs /mnt/goofys
