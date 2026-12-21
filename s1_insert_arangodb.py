import json
import re
import time
from arango import ArangoClient

DATA_FILE = "output/arxiv_500k.jsonl"
BATCH_SIZE = 1000
URL = "http://localhost:8529"
DB_NAME = "arxiv_bench"
COL_NAME = "articles"
USERNAME = "root"
PASSWORD = "password123"

def sanitize_key(raw_id: str, fallback_idx: int) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_\-:.@(),=;$!*'%+]", "_", str(raw_id))
    return cleaned if cleaned else f"doc_{fallback_idx}"

def main():
    client = ArangoClient(hosts=URL)
    db = client.db(DB_NAME, username=USERNAME, password=PASSWORD)
    col = db.collection(COL_NAME)

    col.truncate()
    print(f"Koleksi '{COL_NAME}' dikosongkan. Count awal: {col.count()}")

    start = time.perf_counter()
    count = 0
    total_created = 0
    total_errors = 0
    batch = []

    with open(DATA_FILE, "r", encoding="utf-8") as f:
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
    throughput = final_count / elapsed

    print("\n=== HASIL S1 BULK INSERT ARANGODB ===")
    print(f"Diproses      : {count:,}")
    print(f"Created       : {total_created:,}")
    print(f"Errors        : {total_errors}")
    print(f"Count di DB   : {final_count:,}  (WAJIB 500,000)")
    print(f"Total Waktu   : {elapsed:.2f} detik")
    print(f"Throughput    : {throughput:.2f} ops/detik")

if __name__ == "__main__":
    main()
