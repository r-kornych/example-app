from pathlib import PurePosixPath

from ocr_pipeline.contracts import PageRef
from ocr_pipeline.runner.job import RunJob


def run_intake(job: RunJob) -> None:
    """List pages in the roll source and copy them into the run prefix. Already copied pages are skipped."""
    source_keys = job.storage.list_keys(job.message.roll_source_prefix)
    for index, source_key in enumerate(source_keys):
        source_path = PurePosixPath(source_key)
        page_ref = PageRef(page_id=source_path.stem, index=index, source_key=source_key)
        run_page_key = f"{job.message.run_prefix}/pages/{source_path.name}"
        if not job.storage.exists(run_page_key):
            job.storage.write_bytes(run_page_key, job.storage.read_bytes(source_key))
        job.page_refs.append(page_ref.model_copy(update={"source_key": run_page_key}))
