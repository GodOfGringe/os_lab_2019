"""
native_s3.py — хранилище «S3 напрямую через boto3» (без FUSE).

Каждый метод — один HTTP-запрос к S3: put_object, get_object и т.д.
Адрес и ключи доступа берутся из переменных окружения (см. docker-compose.yml).
"""
import os

import boto3

from benchmark.base import Storage


def make_client():
    """Создать клиента S3, который ходит в наш MinIO."""
    return boto3.client('s3', endpoint_url=os.environ['S3_ENDPOINT'])


class S3Storage(Storage):

    def __init__(self, name):
        self.name = name
        self.s3 = make_client()
        self.bucket = os.environ['S3_BUCKET']
        self.prefix = name + '/'  # все объекты теста получают имя вида boto3/...

    def write(self, key, data):
        self.s3.put_object(Bucket=self.bucket, Key=self.prefix + key, Body=data)

    def read(self, key):
        response = self.s3.get_object(Bucket=self.bucket, Key=self.prefix + key)
        return response['Body'].read()

    def read_range(self, key, offset, size):
        # HTTP-заголовок Range: bytes=начало-конец (конец включительно)
        byte_range = 'bytes=%d-%d' % (offset, offset + size - 1)
        response = self.s3.get_object(Bucket=self.bucket, Key=self.prefix + key,
                                      Range=byte_range)
        return response['Body'].read()

    def stat(self, key):
        response = self.s3.head_object(Bucket=self.bucket, Key=self.prefix + key)
        return response['ContentLength']

    def delete(self, key):
        self.s3.delete_object(Bucket=self.bucket, Key=self.prefix + key)

    def cleanup(self):
        # list_objects_v2 возвращает не больше 1000 объектов за раз,
        # поэтому удаляем, пока объекты с нашим префиксом не закончатся
        while True:
            response = self.s3.list_objects_v2(Bucket=self.bucket, Prefix=self.prefix)
            if 'Contents' not in response:
                break
            for obj in response['Contents']:
                self.s3.delete_object(Bucket=self.bucket, Key=obj['Key'])


if __name__ == '__main__':
    # python3 -m benchmark.native_s3 — создать bucket, если его ещё нет
    s3 = make_client()
    try:
        s3.create_bucket(Bucket=os.environ['S3_BUCKET'])
    except s3.exceptions.BucketAlreadyOwnedByYou:
        pass  # bucket уже есть — ничего делать не нужно
