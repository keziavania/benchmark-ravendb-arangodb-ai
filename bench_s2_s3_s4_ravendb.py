import json
import random
import time
import numpy as np
from ravendb import DocumentStore

URL = "http://localhost:8080"
DB_NAME = "arxiv_bench"
DATA_FILE = "output/arxiv_500k.jsonl"

NUM_READS = 10000    # S2: 10.000 operasi baca acak
NUM_QUERIES = 50     # S3: 50 kali kueri filter & agregasi
NUM_UPDATES = 10000  # S4: 10.000 operasi update

def calc_stats(latencies_ms, total_time):
    arr = np.array(latencies_ms)
    throughput = len(latencies_ms) / total_time
    return {
        "throughput": throughput,
        "avg": float(np.mean(arr)),
        "p95": float(np.percentile(arr, 95)),
        "p99": float(np.percentile(arr, 99)),
    }

def main():
    store = DocumentStore(urls=[URL], database=DB_NAME)
    store.initialize()

    print("Memuat sampel ID dokumen dari dataset...")
    all_ids = []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i >= NUM_READS:
                break
            doc = json.loads(line)
            all_ids.append(f"articles/{doc['id']}")

    print(f"Total sampel ID siap: {len(all_ids):,}")
    sample_ids_read = all_ids.copy()
    random.shuffle(sample_ids_read)
    sample_ids_update = all_ids[:NUM_UPDATES].copy()
    random.shuffle(sample_ids_update)

    # --- S2: READ BY KEY ---
    print(f"\nMenjalankan S2 (Read by Key: {len(sample_ids_read):,} ops)...")
    lat_s2 = []
    t0_s2 = time.perf_counter()
    for doc_id in sample_ids_read:
        s = time.perf_counter()
        with store.open_session() as session:
            session.load(doc_id, dict)
        lat_s2.append((time.perf_counter() - s) * 1000)
    res_s2 = calc_stats(lat_s2, time.perf_counter() - t0_s2)
    print(f"S2 -> Throughput: {res_s2['throughput']:.2f} ops/s | Avg: {res_s2['avg']:.3f} ms | P95: {res_s2['p95']:.3f} ms | P99: {res_s2['p99']:.3f} ms")

    # --- S3: QUERY FILTER & AGREGASI (RQL) ---
    print(f"\nMenjalankan S3 (Query Filter & Agregasi: {NUM_QUERIES} ops)...")
    rql_query = """
    from index 'Articles/ByCategoryAndDate'
    where search(categories, 'cs.*')
    limit 100
    """
    lat_s3 = []
    t0_s3 = time.perf_counter()
    for _ in range(NUM_QUERIES):
        s = time.perf_counter()
        with store.open_session() as session:
            list(session.advanced.raw_query(rql_query, object_type=dict))
        lat_s3.append((time.perf_counter() - s) * 1000)
    res_s3 = calc_stats(lat_s3, time.perf_counter() - t0_s3)
    print(f"S3 -> Throughput: {res_s3['throughput']:.2f} ops/s | Avg: {res_s3['avg']:.3f} ms | P95: {res_s3['p95']:.3f} ms | P99: {res_s3['p99']:.3f} ms")

    # --- S4: UPDATE ---
    print(f"\nMenjalankan S4 (Update: {len(sample_ids_update):,} ops)...")
    lat_s4 = []
    t0_s4 = time.perf_counter()
    for doc_id in sample_ids_update:
        s = time.perf_counter()
        with store.open_session() as session:
            doc = session.load(doc_id, dict)
            if doc is not None:
                doc["bench_updated"] = True
                session.save_changes()
        lat_s4.append((time.perf_counter() - s) * 1000)
    res_s4 = calc_stats(lat_s4, time.perf_counter() - t0_s4)
    print(f"S4 -> Throughput: {res_s4['throughput']:.2f} ops/s | Avg: {res_s4['avg']:.3f} ms | P95: {res_s4['p95']:.3f} ms | P99: {res_s4['p99']:.3f} ms")

    store.close()

if __name__ == "__main__":
    main()