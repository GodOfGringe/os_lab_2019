"""
base.py — общий интерфейс хранилища.

Любое хранилище в бенчмарке (папка на диске, папка s3fs, папка goofys
или S3 через boto3) умеет одни и те же действия. Поэтому одни и те же
нагрузки из workloads.py можно запускать на любом хранилище.
"""


class Storage:
    name = 'base'  # название хранилища для таблиц и графиков

    def write(self, key, data):
        """Записать байты data в объект с именем key."""
        raise NotImplementedError

    def read(self, key):
        """Прочитать объект key целиком."""
        raise NotImplementedError

    def read_range(self, key, offset, size):
        """Прочитать size байт объекта key, начиная с позиции offset."""
        raise NotImplementedError

    def stat(self, key):
        """Узнать размер объекта key (операция с метаданными)."""
        raise NotImplementedError

    def delete(self, key):
        """Удалить объект key."""
        raise NotImplementedError

    def cleanup(self):
        """Удалить всё, что создал бенчмарк."""
        raise NotImplementedError
