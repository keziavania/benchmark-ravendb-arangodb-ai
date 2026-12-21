"""S1: Benchmark Bulk Insert 500K dokumen ke RavenDB dan ArangoDB."""

import argparse
import json
import re
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATA_FILE = BASE_DIR / "output" / "arxiv_500k.jsonl"
BATCH_SIZE = 1000

RAVEN_URL = "http://localhost:8080"
ARANGO_URL = "http://localhost:8529"
DB_NAME = "arxiv_bench"
COL_NAME = "articles"
ARANGO_USER = "root"
ARANGO_PASS = "password123"


def run_ravendb(data_file: Path) -> dict:
    """Menjalankan skenario S1 Bulk Insert pada RavenDB."""
    from ravendb import DocumentStore

    store = DocumentStore(urls=[RAVEN_URL], database=DB_NAME)
    store.initialize()

    start = time.perf_counter()
    count = 0
    batch = []

    try:
        with data_file.open("r", encoding="utf-8") as f:
            for line in f:
                doc = json.loads(line)
                doc_id = f"articles/{doc['id']}"
                batch.append((doc_id, doc))
                if len(batch) >= BATCH_SIZE:
                    with store.bulk_insert() as bi:
                        for d_id, d in batch:
                            bi.store_as(d, d_id, {"@collection": "Articles"})
                    count += len(batch)
                    batch.clear()
                    if count % 50000 == 0:
                        print(f"[RavenDB] Inserted: {count:,} docs...")

            if batch:
                with store.bulk_insert() as bi:
                    for d_id, d in batch:
                        bi.store_as(d, d_id, {"@collection": "Articles"})
                count += len(batch)
    finally:
        store.close()

    elapsed = time.perf_counter() - start
    throughput = count / elapsed if elapsed > 0 else 0.0
    print("\n=== HASIL S1 BULK INSERT RAVENDB ===")
    print(f"Total Dokumen : {count:,}")
    print(f"Total Waktu   : {elapsed:.2f} detik")
    print(f"Throughput    : {throughput:.2f} ops/detik")
    return {"db": "ravendb", "count": count, "elapsed_s": elapsed, "throughput": throughput}


def sanitize_key(raw_id: str, fallback_idx: int) -> str:
    """Membersihkan karakter tidak valid untuk _key ArangoDB."""
    cleaned = re.sub(r"[^a-zA-Z0-9_\-:.@(),=;$!*'%+]", "_", str(raw_id))
    return cleaned if cleaned else f"doc_{fallback_idx}"


def run_arangodb(data_file: Path) -> dict:
    """Menjalankan skenario S1 Bulk Insert pada ArangoDB."""
    from arango import ArangoClient

    client = ArangoClient(hosts=ARANGO_URL)
    db = client.db(DB_NAME, username=ARANGO_USER, password=ARANGO_PASS)
    col = db.collection(COL_NAME)

    col.truncate()
    print(f"Koleksi '{COL_NAME}' dikosongkan. Count awal: {col.count()}")

    start = time.perf_counter()
    count = 0
    total_created = 0
    total_errors = 0
    batch = []

    with data_file.open("r", encoding="utf-8") as f:
        for idx, line in enumerate(f, start=1):
            doc = json.loads(line)
            doc["_key"] = sanitize_key(doc.get("id", idx), idx)
            batch.append(doc)

            if len(batch) >= BATCH_SIZE:
                res = col.import_bulk(batch, on_duplicate="replace")
                total_created += res.get("created", 0)
                total_errors += res.get("errors", 0)
                count += len(batch)
                batch.clear()
                if count % 50000 == 0:
                    print(f"[ArangoDB] Processed: {count:,} | Created: {total_created:,} | Errors: {total_errors}")

        if batch:
            res = col.import_bulk(batch, on_duplicate="replace")
            total_created += res.get("created", 0)
            total_errors += res.get("errors", 0)
            count += len(batch)

    elapsed = time.perf_counter() - start
    final_count = col.count()
    throughput = final_count / elapsed if elapsed > 0 else 0.0

    print("\n=== HASIL S1 BULK INSERT ARANGODB ===")
    print(f"Diproses      : {count:,}")
    print(f"Created       : {total_created:,}")
    print(f"Errors        : {total_errors}")
    print(f"Count di DB   : {final_count:,}  (WAJIB 500,000)")
    print(f"Total Waktu   : {elapsed:.2f} detik")
    print(f"Throughput    : {throughput:.2f} ops/detik")
    return {
        "db": "arangodb",
        "count": count,
        "created": total_created,
        "errors": total_errors,
        "final_count": final_count,
        "elapsed_s": elapsed,
        "throughput": throughput,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="S1 Bulk Insert Benchmark (RavenDB & ArangoDB)")
    parser.add_argument("--db", choices=["all", "ravendb", "arangodb"], default="all")
    parser.add_argument("--data-file", type=Path, default=DEFAULT_DATA_FILE)
    args = parser.parse_args()

    if args.db in ("all", "ravendb"):
        run_ravendb(args.data_file)
    if args.db in ("all", "arangodb"):
        run_arangodb(args.data_file)


if __name__ == "__main__":
    main()
