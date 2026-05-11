import csv
import math
import sys
from pathlib import Path


def percentile(values, p):
    if not values:
        return 0
    values = sorted(values)
    k = (len(values) - 1) * (p / 100)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return values[int(k)]
    d0 = values[f] * (c - k)
    d1 = values[c] * (k - f)
    return d0 + d1


def safe_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return default


def safe_int(value, default=0):
    try:
        return int(float(value))
    except Exception:
        return default


def main():
    if len(sys.argv) < 3:
        print("Uso: python jmeter_to_prometheus.py <input_jtl> <output_prom>")
        sys.exit(1)

    input_jtl = Path(sys.argv[1])
    output_prom = Path(sys.argv[2])

    if not input_jtl.exists():
        print(f"ERROR: no existe el archivo {input_jtl}")
        sys.exit(1)

    elapsed_times = []
    timestamps = []
    total = 0
    passed = 0
    failed = 0

    with input_jtl.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)

        required_columns = {"timeStamp", "elapsed", "success"}
        if not reader.fieldnames or not required_columns.issubset(set(reader.fieldnames)):
            print("ERROR: el .jtl no tiene las columnas esperadas: timeStamp, elapsed, success")
            sys.exit(1)

        for row in reader:
            total += 1

            elapsed = safe_int(row.get("elapsed", 0))
            success = str(row.get("success", "")).strip().lower()
            ts = safe_int(row.get("timeStamp", 0))

            elapsed_times.append(elapsed)
            timestamps.append(ts)

            if success == "true":
                passed += 1
            else:
                failed += 1

    if total == 0:
        avg_rt = min_rt = max_rt = p90 = p95 = p99 = error_rate = throughput = 0
    else:
        avg_rt = sum(elapsed_times) / total
        min_rt = min(elapsed_times)
        max_rt = max(elapsed_times)
        p90 = percentile(elapsed_times, 90)
        p95 = percentile(elapsed_times, 95)
        p99 = percentile(elapsed_times, 99)
        error_rate = failed / total

        if len(timestamps) > 1:
            duration_seconds = (max(timestamps) - min(timestamps)) / 1000
            throughput = total / duration_seconds if duration_seconds > 0 else 0
        else:
            throughput = 0

    metrics = f"""# HELP qa_perf_tests_total Total de requests ejecutados
# TYPE qa_perf_tests_total gauge
qa_perf_tests_total {total}

# HELP qa_perf_tests_passed Total de requests exitosos
# TYPE qa_perf_tests_passed gauge
qa_perf_tests_passed {passed}

# HELP qa_perf_tests_failed Total de requests fallidos
# TYPE qa_perf_tests_failed gauge
qa_perf_tests_failed {failed}

# HELP qa_perf_error_rate Porcentaje de error sobre el total (0 a 1)
# TYPE qa_perf_error_rate gauge
qa_perf_error_rate {error_rate:.6f}

# HELP qa_perf_avg_response_time_ms Tiempo de respuesta promedio en ms
# TYPE qa_perf_avg_response_time_ms gauge
qa_perf_avg_response_time_ms {avg_rt:.2f}

# HELP qa_perf_min_response_time_ms Tiempo de respuesta mínimo en ms
# TYPE qa_perf_min_response_time_ms gauge
qa_perf_min_response_time_ms {min_rt}

# HELP qa_perf_max_response_time_ms Tiempo de respuesta máximo en ms
# TYPE qa_perf_max_response_time_ms gauge
qa_perf_max_response_time_ms {max_rt}

# HELP qa_perf_p90_response_time_ms Percentil 90 en ms
# TYPE qa_perf_p90_response_time_ms gauge
qa_perf_p90_response_time_ms {p90:.2f}

# HELP qa_perf_p95_response_time_ms Percentil 95 en ms
# TYPE qa_perf_p95_response_time_ms gauge
qa_perf_p95_response_time_ms {p95:.2f}

# HELP qa_perf_p99_response_time_ms Percentil 99 en ms
# TYPE qa_perf_p99_response_time_ms gauge
qa_perf_p99_response_time_ms {p99:.2f}

# HELP qa_perf_throughput_rps Throughput promedio en requests por segundo
# TYPE qa_perf_throughput_rps gauge
qa_perf_throughput_rps {throughput:.4f}
"""

    output_prom.parent.mkdir(parents=True, exist_ok=True)
    output_prom.write_text(metrics, encoding="utf-8")
    print(f"OK: métricas Prometheus generadas en {output_prom}")


if __name__ == "__main__":
    main()