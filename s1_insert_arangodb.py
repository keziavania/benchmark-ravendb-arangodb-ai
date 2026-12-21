import json
import time
from arango import ArangoClient

DATA_FILE = "output/arxiv_500k.jsonl"
BATCH_SIZE = 1000
URL = "http://localhost:8529"
DB_NAME = "arxiv_bench"
COL_NAME = "articles"
USERNAME = "root"
PASSWORD = "password123"

def main():
    client = ArangoClient(hosts=URL)
    db = client.db(DB_NAME, username=USERNAME, password=PASSWORD)
    col = db.collection(COL_NAME)

    start = time.perf_counter()
    count = 0
    batch = []

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            doc = json.loads(line)
            # Sesuai laporan: memetakan id unik ke field _key di ArangoDB
            doc["_key"] = str(doc["id"]).replace("/", "_")
            batch.append(doc)

            if len(batch) >= BATCH_SIZE:
                col.import_bulk(batch, overwrite=True)
                count += len(batch)
                batch.clear()
                if count % 50000 == 0:
                    print(f"[ArangoDB] Inserted: {count:,} docs...")

        if batch:
            col.import_bulk(batch, overwrite=True)
            count += len(batch)

    elapsed = time.perf_counter() - start
    throughput = count / elapsed
    print("\n=== HASIL S1 BULK INSERT ARANGODB ===")
    print(f"Total Dokumen : {count:,}")
    print(f"Total Waktu   : {elapsed:.2f} detik")
    print(f"Throughput    : {throughput:.2f} ops/detik")

if __name__ == "__main__":
    main()