"""S3: Benchmark Query Filter & Agregasi (50 operasi) pada RavenDB dan ArangoDB."""

import argparse
import time
import numpy as np

RAVEN_URL = "http://localhost:8080"
ARANGO_URL = "http://localhost:8529"
DB_NAME = "arxiv_bench"
ARANGO_USER = "root"
ARANGO_PASS = "password123"
NUM_QUERIES = 50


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


def run_ravendb(num_queries: int) -> dict:
    """Menjalankan S3 Query Filter & Agregasi (RQL) pada RavenDB."""
    from ravendb import DocumentStore

    store = DocumentStore(urls=[RAVEN_URL], database=DB_NAME)
    store.initialize()

    rql_query = """
    from index 'Articles/ByCategoryAndDate'
    where search(categories, 'cs.*')
    limit 100
    """

    try:
        print(f"\n[RavenDB] Menjalankan S3 (Query Filter & Agregasi: {num_queries} ops)...")
        latencies = []
        t0 = time.perf_counter()
        for _ in range(num_queries):
            s = time.perf_counter()
            with store.open_session() as session:
                list(session.advanced.raw_query(rql_query, object_type=dict))
            latencies.append((time.perf_counter() - s) * 1000)

        res = calc_stats(latencies, time.perf_counter() - t0)
        print(
            f"[RavenDB] S3 -> Throughput: {res['throughput']:.2f} ops/s | "
            f"Avg: {res['avg']:.3f} ms | P95: {res['p95']:.3f} ms | P99: {res['p99']:.3f} ms"
        )
        return res
    finally:
        store.close()


def run_arangodb(num_queries: int) -> dict:
    """Menjalankan S3 Query Filter & Agregasi (AQL) pada ArangoDB."""
    from arango import ArangoClient

    client = ArangoClient(hosts=ARANGO_URL)
    db = client.db(DB_NAME, username=ARANGO_USER, password=ARANGO_PASS)

    aql_query = """
    FOR doc IN articles
        FILTER doc.categories LIKE '%cs.%'
        COLLECT cat = doc.categories WITH COUNT INTO total
        SORT total DESC
        LIMIT 10
        RETURN { categories: cat, total }
    """

    print(f"\n[ArangoDB] Menjalankan S3 (Query Filter & Agregasi: {num_queries} ops)...")
    latencies = []
    t0 = time.perf_counter()
    for _ in range(num_queries):
        s = time.perf_counter()
        list(db.aql.execute(aql_query))
        latencies.append((time.perf_counter() - s) * 1000)

    res = calc_stats(latencies, time.perf_counter() - t0)
    print(
        f"[ArangoDB] S3 -> Throughput: {res['throughput']:.2f} ops/s | "
        f"Avg: {res['avg']:.3f} ms | P95: {res['p95']:.3f} ms | P99: {res['p99']:.3f} ms"
    )
    return res


def main() -> None:
    parser = argparse.ArgumentParser(description="S3 Query Filter & Agregasi Benchmark")
    parser.add_argument("--db", choices=["all", "ravendb", "arangodb"], default="all")
    parser.add_argument("--num-queries", type=int, default=NUM_QUERIES)
    args = parser.parse_args()

    if args.db in ("all", "ravendb"):
        run_ravendb(args.num_queries)
    if args.db in ("all", "arangodb"):
        run_arangodb(args.num_queries)


if __name__ == "__main__":
    main()
