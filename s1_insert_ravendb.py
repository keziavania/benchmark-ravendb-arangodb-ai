import json
import time
from ravendb import DocumentStore

DATA_FILE = "output/arxiv_500k.jsonl"
BATCH_SIZE = 1000
URL = "http://localhost:8080"
DB_NAME = "arxiv_bench"

def main():
    store = DocumentStore(urls=[URL], database=DB_NAME)
    store.initialize()

    start = time.perf_counter()
    count = 0
    batch = []

    with open(DATA_FILE, "r", encoding="utf-8") as f:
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

    elapsed = time.perf_counter() - start
    throughput = count / elapsed
    print("\n=== HASIL S1 BULK INSERT RAVENDB ===")
    print(f"Total Dokumen : {count:,}")
    print(f"Total Waktu   : {elapsed:.2f} detik")
    print(f"Throughput    : {throughput:.2f} ops/detik")
    store.close()

if __name__ == "__main__":
    main()