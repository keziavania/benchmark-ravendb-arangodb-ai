import random
import time
import numpy as np
from arango import ArangoClient

URL = "http://localhost:8529"
DB_NAME = "arxiv_bench"
COL_NAME = "articles"
USERNAME = "root"
PASSWORD = "password123"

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
    client = ArangoClient(hosts=URL)
    db = client.db(DB_NAME, username=USERNAME, password=PASSWORD)
    col = db.collection(COL_NAME)

    print("Memuat sampel _key langsung dari ArangoDB...")
    cursor = db.aql.execute(f"FOR d IN {COL_NAME} LIMIT {NUM_READS} RETURN d._key")
    all_keys = list(cursor)

    if len(all_keys) < NUM_READS:
        print(f"Peringatan: Hanya ditemukan {len(all_keys)} dokumen di koleksi {COL_NAME}.")

    sample_keys_read = all_keys.copy()
    random.shuffle(sample_keys_read)
    sample_keys_update = all_keys[:NUM_UPDATES].copy()
    random.shuffle(sample_keys_update)

    # --- S2: READ BY KEY ---
    print(f"\nMenjalankan S2 (Read by Key: {len(sample_keys_read):,} ops)...")
    lat_s2 = []
    t0_s2 = time.perf_counter()
    for k in sample_keys_read:
        s = time.perf_counter()
        col.get(k)
        lat_s2.append((time.perf_counter() - s) * 1000)
    res_s2 = calc_stats(lat_s2, time.perf_counter() - t0_s2)
    print(f"S2 -> Throughput: {res_s2['throughput']:.2f} ops/s | Avg: {res_s2['avg']:.3f} ms | P95: {res_s2['p95']:.3f} ms | P99: {res_s2['p99']:.3f} ms")

    # --- S3: QUERY FILTER & AGREGASI ---
    print(f"\nMenjalankan S3 (Query Filter & Agregasi: {NUM_QUERIES} ops)...")
    aql_query = """
    FOR doc IN articles
        FILTER doc.categories LIKE '%cs.%'
        COLLECT cat = doc.categories WITH COUNT INTO total
        SORT total DESC
        LIMIT 10
        RETURN { categories: cat, total }
    """
    lat_s3 = []
    t0_s3 = time.perf_counter()
    for _ in range(NUM_QUERIES):
        s = time.perf_counter()
        list(db.aql.execute(aql_query))
        lat_s3.append((time.perf_counter() - s) * 1000)
    res_s3 = calc_stats(lat_s3, time.perf_counter() - t0_s3)
    print(f"S3 -> Throughput: {res_s3['throughput']:.2f} ops/s | Avg: {res_s3['avg']:.3f} ms | P95: {res_s3['p95']:.3f} ms | P99: {res_s3['p99']:.3f} ms")

    # --- S4: UPDATE ---
    print(f"\nMenjalankan S4 (Update: {len(sample_keys_update):,} ops)...")
    lat_s4 = []
    t0_s4 = time.perf_counter()
    for k in sample_keys_update:
        s = time.perf_counter()
        col.update({"_key": k, "bench_updated": True})
        lat_s4.append((time.perf_counter() - s) * 1000)
    res_s4 = calc_stats(lat_s4, time.perf_counter() - t0_s4)
    print(f"S4 -> Throughput: {res_s4['throughput']:.2f} ops/s | Avg: {res_s4['avg']:.3f} ms | P95: {res_s4['p95']:.3f} ms | P99: {res_s4['p99']:.3f} ms")

if __name__ == "__main__":
    main()