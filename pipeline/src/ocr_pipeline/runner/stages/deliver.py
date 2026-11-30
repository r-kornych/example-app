import sqlite3
import tempfile
from pathlib import Path

from ocr_pipeline.runner.job import RunJob


def quote_identifier(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def build_db3(job: RunJob, database_path: Path) -> None:
    columns = ["page_id", *job.profile.column_map.values()]
    with sqlite3.connect(database_path) as connection:
        column_definitions = ", ".join(f"{quote_identifier(column)} TEXT" for column in columns)
        connection.execute(f"CREATE TABLE records ({column_definitions})")
        placeholders = ", ".join("?" for _ in columns)
        quoted_columns = ", ".join(quote_identifier(column) for column in columns)
        rows = [
            [record.page_id, *(record.values.get(field_name) for field_name in job.profile.column_map)]
            for record in job.records
        ]
        connection.executemany(f"INSERT INTO records ({quoted_columns}) VALUES ({placeholders})", rows)
    connection.close()


def run_deliver(job: RunJob) -> None:
    """Write the .db3 only when every page was read and keyed; a run is never partially delivered."""
    if job.failures:
        return
    with tempfile.TemporaryDirectory() as temporary_directory:
        database_path = Path(temporary_directory) / "deliverable.db3"
        build_db3(job, database_path)
        delivered_key = f"{job.message.run_prefix}/deliverable/{job.message.roll_id}.db3"
        job.storage.write_bytes(delivered_key, database_path.read_bytes())
    job.delivered_key = delivered_key
