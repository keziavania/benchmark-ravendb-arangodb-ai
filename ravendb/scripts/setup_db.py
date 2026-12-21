"""Inisialisasi database dan index RavenDB untuk benchmark arXiv."""

import argparse
from ravendb import DocumentStore
from ravendb.documents.indexes import AbstractIndexCreationTask, FieldIndexing
from ravendb.serverwide.operations.common import CreateDatabaseOperation
from ravendb.serverwide.database_record import DatabaseRecord


class ArticlesByCategoryAndDate(AbstractIndexCreationTask):
    """Index full-text pada field categories untuk skenario kueri S3."""

    def __init__(self):
        super().__init__()
        self.map = (
            "from doc in docs.Articles "
            "select new { doc.categories, doc.arxiv_id, doc.title }"
        )
        self._index("categories", FieldIndexing.SEARCH)

    @property
    def index_name(self) -> str:
        return "Articles/ByCategoryAndDate"


def setup_ravendb(url: str, db_name: str) -> None:
    """Membuat database (jika belum ada) dan mendaftarkan index benchmark."""
    store = DocumentStore(urls=[url], database=db_name)
    store.initialize()

    try:
        try:
            store.maintenance.server.send(CreateDatabaseOperation(DatabaseRecord(db_name)))
            print(f"[RavenDB] Database '{db_name}' berhasil dibuat.")
        except Exception as exc:
            if "already exists" in str(exc).lower() or "conflict" in str(exc).lower():
                print(f"[RavenDB] Database '{db_name}' sudah tersedia.")
            else:
                raise

        ArticlesByCategoryAndDate().execute(store)
        print("[RavenDB] Index 'Articles/ByCategoryAndDate' berhasil dibuat/diperbarui.")
    finally:
        store.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Setup database dan index RavenDB.")
    parser.add_argument("--url", default="http://localhost:8080", help="URL server RavenDB")
    parser.add_argument("--db", default="arxiv_bench", help="Nama database RavenDB")
    args = parser.parse_args()
    setup_ravendb(args.url, args.db)


if __name__ == "__main__":
    main()
