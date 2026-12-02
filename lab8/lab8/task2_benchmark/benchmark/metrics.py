"""
metrics.py — замер времени операций и расчёт метрик.

Использование:
    m = Metrics()
    m.start(); storage.write(...); m.stop(число_байт)
    m.summary()  ->  словарь с throughput, IOPS и latency
"""
import statistics
import time

MB = 1024 * 1024


class Metrics:

    def __init__(self):
        self.latencies = []   # длительность каждой операции, в секундах
        self.total_bytes = 0  # сколько байт записано/прочитано
        self.started = 0.0    # момент начала текущей операции

    def start(self):
        """Запомнить момент начала операции."""
        self.started = time.perf_counter()  # точный таймер

    def stop(self, nbytes=0):
        """Операция закончилась: сохранить её длительность и объём данных."""
        self.latencies.append(time.perf_counter() - self.started)
        self.total_bytes += nbytes

    def summary(self):
        """Посчитать итоговые метрики."""
        total_time = sum(self.latencies)                # общее время всех операций
        ms = [t * 1000 for t in self.latencies]         # переводим в миллисекунды
        # quantiles(n=100) делит данные на 100 частей и даёт 99 границ:
        # [94] — 95-й перцентиль, [98] — 99-й перцентиль
        percentiles = statistics.quantiles(ms, n=100)
        return {
            'operations': len(ms),
            'throughput_mbps': self.total_bytes / MB / total_time,  # МБ в секунду
            'iops': len(ms) / total_time,                           # операций в секунду
            'latency_avg_ms': statistics.mean(ms),
            'latency_p95_ms': percentiles[94],
            'latency_p99_ms': percentiles[98],
        }
