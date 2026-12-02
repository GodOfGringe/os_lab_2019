"""
visualize.py — графики по результатам бенчмарка.

Можно запустить отдельно, чтобы перерисовать графики по сохранённому JSON:
    python3 -m benchmark.visualize results/results.json
"""
import json
import sys

import matplotlib
matplotlib.use('Agg')  # рисуем сразу в файл, без окна на экране
import matplotlib.pyplot as plt

COLORS = ['#2ecc71', '#3498db', '#e74c3c', '#9b59b6']


def bar_chart(groups, series, ylabel, title, path):
    """
    Сгруппированная столбчатая диаграмма.
    groups — подписи групп по оси X, например ['sequential_write', 'small_files']
    series — словарь {название: [значение для каждой группы]}, одна серия = один цвет
    """
    width = 0.8 / len(series)  # ширина одного столбика
    plt.figure(figsize=(11, 6))
    for i, name in enumerate(series):
        # Сдвигаем столбики каждой серии вправо, чтобы они стояли рядом
        xs = [g + i * width for g in range(len(groups))]
        bars = plt.bar(xs, series[name], width, label=name, color=COLORS[i])
        plt.bar_label(bars, fmt='%.1f', fontsize=7)  # подписи значений над столбиками
    # Подписи групп — посередине каждой группы столбиков
    plt.xticks([g + width * (len(series) - 1) / 2 for g in range(len(groups))], groups)
    plt.yscale('log')  # значения отличаются в сотни раз, поэтому логарифмическая шкала
    plt.ylabel(ylabel)
    plt.title(title)
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()


def make_all(results, out_dir):
    """Нарисовать все графики. results[хранилище][нагрузка] = словарь метрик."""
    storages = list(results)
    workloads = list(results[storages[0]])

    # 1. Пропускная способность — только для нагрузок, где передаются данные
    data_workloads = ['sequential_write', 'sequential_read', 'small_files']
    series = {}
    for s in storages:
        series[s] = [results[s][w]['throughput_mbps'] for w in data_workloads]
    bar_chart(data_workloads, series, 'МБ/с (лог. шкала)', 'Throughput',
              out_dir + '/throughput.png')

    # 2. IOPS — для всех нагрузок
    series = {}
    for s in storages:
        series[s] = [results[s][w]['iops'] for w in workloads]
    bar_chart(workloads, series, 'операций/с (лог. шкала)', 'IOPS', out_dir + '/iops.png')

    # 3. Задержки avg / p95 / p99 — отдельный график на каждую нагрузку
    for w in workloads:
        series = {}
        for metric in ['avg', 'p95', 'p99']:
            series[metric] = [results[s][w]['latency_%s_ms' % metric] for s in storages]
        bar_chart(storages, series, 'мс (лог. шкала)', 'Latency: ' + w,
                  out_dir + '/latency_' + w + '.png')


if __name__ == '__main__':
    json_path = sys.argv[1]
    with open(json_path) as f:
        make_all(json.load(f), json_path.rsplit('/', 1)[0])
