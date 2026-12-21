"""S2: Benchmark Read by Key (10.000 operasi baca acak) pada RavenDB dan ArangoDB."""

import argparse
import json
import random
import time
from pathlib import Path
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATA_FILE = BASE_DIR / "output" / "arxiv_500k.jsonl"

RAVEN_URL = "http://localhost:8080"
ARANGO_URL = "http://localhost:8529"
DB_NAME = "arxiv_bench"
COL_NAME = "articles"
ARANGO_USER = "root"
ARANGO_PASS = "password123"
NUM_READS = 10000


def calc_stats(latencies_ms: list[float], total_time: float) -> dict:
    """Menghitung metrik throughput serta latensi rata-rata, P95, dan P99."""
    arr = np.array(latencies_ms)
    throughput = len(latencies_ms) / total_time if total_time > 0 else 0.0
    return {
        "throughput": throughput,
        "avg": float(np.mean(arr)),
        "p95": float(np.percentile(arr, 95)),
        "p99": float(np.percentile(arr, 99)),
    }


def run_ravendb(data_file: Path, num_reads: int) -> dict:
    """Menjalankan S2 Read by Key pada RavenDB."""
    from ravendb import DocumentStore

    store = DocumentStore(urls=[RAVEN_URL], database=DB_NAME)
    store.initialize()

    try:
        all_ids = []
        with data_file.open("r", encoding="utf-8") as f:
            for i, line in enumerate(f):
                if i >= num_reads:
                    break
                doc = json.loads(line)
                all_ids.append(f"articles/{doc['id']}")

        random.shuffle(all_ids)
        print(f"\n[RavenDB] Menjalankan S2 (Read by Key: {len(all_ids):,} ops)...")
        latencies = []
        t0 = time.perf_counter()
        for doc_id in all_ids:
            s = time.perf_counter()
            with store.open_session() as session:
                session.load(doc_id, dict)
            latencies.append((time.perf_counter() - s) * 1000)

        res = calc_stats(latencies, time.perf_counter() - t0)
        print(
            f"[RavenDB] S2 -> Throughput: {res['throughput']:.2f} ops/s | "
            f"Avg: {res['avg']:.3f} ms | P95: {res['p95']:.3f} ms | P99: {res['p99']:.3f} ms"
        )
        return res
    finally:
        store.close()


def run_arangodb(num_reads: int) -> dict:
    """Menjalankan S2 Read by Key pada ArangoDB."""
    from arango import ArangoClient

    client = ArangoClient(hosts=ARANGO_URL)
    db = client.db(DB_NAME, username=ARANGO_USER, password=ARANGO_PASS)
    col = db.collection(COL_NAME)

    cursor = db.aql.execute(f"FOR d IN {COL_NAME} LIMIT {num_reads} RETURN d._key")
    sample_keys = list(cursor)
    if len(sample_keys) < num_reads:
        print(f"Peringatan: Hanya ditemukan {len(sample_keys)} dokumen di koleksi {COL_NAME}.")

    random.shuffle(sample_keys)
    print(f"\n[ArangoDB] Menjalankan S2 (Read by Key: {len(sample_keys):,} ops)...")
    latencies = []
    t0 = time.perf_counter()
    for key in sample_keys:
        s = time.perf_counter()
        col.get(key)
        latencies.append((time.perf_counter() - s) * 1000)

    res = calc_stats(latencies, time.perf_counter() - t0)
    print(
        f"[ArangoDB] S2 -> Throughput: {res['throughput']:.2f} ops/s | "
        f"Avg: {res['avg']:.3f} ms | P95: {res['p95']:.3f} ms | P99: {res['p99']:.3f} ms"
    )
    return res


def main() -> None:
    parser = argparse.ArgumentParser(description="S2 Read by Key Benchmark (RavenDB & ArangoDB)")
    parser.add_argument("--db", choices=["all", "ravendb", "arangodb"], default="all")
    parser.add_argument("--data-file", type=Path, default=DEFAULT_DATA_FILE)
    parser.add_argument("--num-reads", type=int, default=NUM_READS)
    args = parser.parse_args()

    if args.db in ("all", "ravendb"):
        run_ravendb(args.data_file, args.num_reads)
    if args.db in ("all", "arangodb"):
        run_arangodb(args.num_reads)


if __name__ == "__main__":
    main()
