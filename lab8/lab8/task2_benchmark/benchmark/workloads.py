"""
workloads.py — типы нагрузки.

Каждая функция получает хранилище (storage), выполняет много одинаковых
операций, замеряет каждую и возвращает словарь метрик.
"""
import os
import random

from benchmark.metrics import Metrics

BIG_FILES = 100           # сколько больших файлов
BIG_SIZE = 1024 * 1024    # размер большого файла: 1 МБ
SMALL_FILES = 1000        # сколько маленьких файлов
SMALL_SIZE = 4 * 1024     # размер маленького файла и блока: 4 КБ
RANDOM_OPS = 500          # сколько случайных чтений
META_OPS = 100            # сколько раз повторить create/stat/delete


def sequential_write(storage):
    """Записать 100 файлов по 1 МБ."""
    data = os.urandom(BIG_SIZE)  # случайные байты
    m = Metrics()
    for i in range(BIG_FILES):
        m.start()
        storage.write('big_%d' % i, data)
        m.stop(len(data))
    return m.summary()


def sequential_read(storage):
    """Прочитать целиком 100 файлов по 1 МБ (созданы в sequential_write)."""
    m = Metrics()
    for i in range(BIG_FILES):
        m.start()
        data = storage.read('big_%d' % i)
        m.stop(len(data))
    return m.summary()


def random_read(storage):
    """Читать блоки по 4 КБ из случайных мест случайных больших файлов."""
    random.seed(42)  # одинаковая «случайная» последовательность для всех хранилищ
    m = Metrics()
    for _ in range(RANDOM_OPS):
        key = 'big_%d' % random.randrange(BIG_FILES)
        offset = random.randrange(0, BIG_SIZE, SMALL_SIZE)  # позиция, кратная 4 КБ
        m.start()
        data = storage.read_range(key, offset, SMALL_SIZE)
        m.stop(len(data))
    return m.summary()


def small_files(storage):
    """Записать 1000 маленьких файлов по 4 КБ."""
    data = os.urandom(SMALL_SIZE)
    m = Metrics()
    for i in range(SMALL_FILES):
        m.start()
        storage.write('small_%d' % i, data)
        m.stop(len(data))
    return m.summary()


def metadata_ops(storage):
    """Создать пустой файл, узнать его размер, удалить. Каждая операция замеряется отдельно."""
    m = Metrics()
    for i in range(META_OPS):
        key = 'meta_%d' % i
        m.start()
        storage.write(key, b'')  # create
        m.stop()
        m.start()
        storage.stat(key)        # stat
        m.stop()
        m.start()
        storage.delete(key)      # delete
        m.stop()
    return m.summary()


# Все нагрузки по порядку (sequential_read и random_read
# читают файлы, созданные sequential_write)
WORKLOADS = {
    'sequential_write': sequential_write,
    'sequential_read': sequential_read,
    'random_read': random_read,
    'small_files': small_files,
    'metadata_ops': metadata_ops,
}
