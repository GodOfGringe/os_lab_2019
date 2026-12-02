"""
filesystem.py — хранилище «обычная папка».

Подходит для локального диска и для смонтированных через FUSE
s3fs и goofys: для программы это просто папки.
"""
import os
import shutil

from benchmark.base import Storage


class FileSystemStorage(Storage):

    def __init__(self, name, mount_dir):
        self.name = name
        # Все файлы теста кладём в отдельную подпапку, например /mnt/s3fs/s3fs
        self.dir = os.path.join(mount_dir, name)
        os.makedirs(self.dir, exist_ok=True)

    def path(self, key):
        """Полный путь к файлу с именем key."""
        return os.path.join(self.dir, key)

    def write(self, key, data):
        with open(self.path(key), 'wb') as f:  # 'wb' — запись байтов
            f.write(data)

    def read(self, key):
        with open(self.path(key), 'rb') as f:  # 'rb' — чтение байтов
            return f.read()

    def read_range(self, key, offset, size):
        with open(self.path(key), 'rb') as f:
            f.seek(offset)  # переходим на нужную позицию в файле
            return f.read(size)

    def stat(self, key):
        return os.stat(self.path(key)).st_size

    def delete(self, key):
        os.remove(self.path(key))

    def cleanup(self):
        shutil.rmtree(self.dir)  # удалить папку вместе со всем содержимым
