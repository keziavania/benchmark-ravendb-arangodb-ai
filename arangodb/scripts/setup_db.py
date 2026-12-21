"""Inisialisasi database dan koleksi ArangoDB untuk benchmark arXiv."""

import argparse
from arango import ArangoClient


def setup_arangodb(url: str, db_name: str, col_name: str, username: str, password: str) -> None:
    """Membuat database dan koleksi jika belum ada."""
    client = ArangoClient(hosts=url)
    sys_db = client.db("_system", username=username, password=password)

    if not sys_db.has_database(db_name):
        sys_db.create_database(db_name)
        print(f"[ArangoDB] Database '{db_name}' berhasil dibuat.")
    else:
        print(f"[ArangoDB] Database '{db_name}' sudah tersedia.")

    db = client.db(db_name, username=username, password=password)
    if not db.has_collection(col_name):
        db.create_collection(col_name)
        print(f"[ArangoDB] Koleksi '{col_name}' berhasil dibuat.")
    else:
        print(f"[ArangoDB] Koleksi '{col_name}' sudah tersedia.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Setup database dan koleksi ArangoDB.")
    parser.add_argument("--url", default="http://localhost:8529", help="URL server ArangoDB")
    parser.add_argument("--db", default="arxiv_bench", help="Nama database")
    parser.add_argument("--collection", default="articles", help="Nama koleksi")
    parser.add_argument("--username", default="root", help="Username ArangoDB")
    parser.add_argument("--password", default="password123", help="Password ArangoDB")
    args = parser.parse_args()
    setup_arangodb(args.url, args.db, args.collection, args.username, args.password)


if __name__ == "__main__":
    main()
