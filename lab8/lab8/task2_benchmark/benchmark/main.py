"""
main.py — точка входа бенчмарка.

Запускает каждую нагрузку на каждом хранилище, сохраняет результаты
в results/results.json и рисует графики в results/*.png.
Запуск (внутри контейнера, после монтирования): python3 -m benchmark.main
"""
import json
import os

from benchmark import visualize
from benchmark.filesystem import FileSystemStorage
from benchmark.native_s3 import S3Storage
from benchmark.workloads import WORKLOADS

RESULTS_DIR = 'results'


def drop_caches():
    """Очистить кэш файлов в памяти, чтобы чтение шло из хранилища, а не из RAM."""
    os.sync()  # сначала сбросить на диск всё, что ещё не записано
    with open('/proc/sys/vm/drop_caches', 'w') as f:
        f.write('3')


def main():
    storages = [
        FileSystemStorage('local', '/tmp'),         # локальный диск — точка отсчёта
        FileSystemStorage('s3fs', '/mnt/s3fs'),     # S3 через FUSE (s3fs)
        FileSystemStorage('goofys', '/mnt/goofys'), # S3 через FUSE (goofys)
        S3Storage('boto3'),                         # S3 напрямую через API
    ]

    results = {}
    for storage in storages:
        results[storage.name] = {}
        for name in WORKLOADS:
            drop_caches()
            r = WORKLOADS[name](storage)  # запускаем нагрузку
            results[storage.name][name] = r
            print('%-7s %-17s %9.2f MB/s %9.1f IOPS   avg %8.2f  p95 %8.2f  p99 %8.2f ms' % (
                storage.name, name, r['throughput_mbps'], r['iops'],
                r['latency_avg_ms'], r['latency_p95_ms'], r['latency_p99_ms']))
        storage.cleanup()  # удаляем тестовые файлы (это время не замеряется)

    # Сохраняем «сырые» результаты, чтобы потом можно было перерисовать графики
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(RESULTS_DIR + '/results.json', 'w') as f:
        json.dump(results, f, indent=2)

    visualize.make_all(results, RESULTS_DIR)
    print('Результаты и графики сохранены в папку', RESULTS_DIR)


if __name__ == '__main__':
    main()
