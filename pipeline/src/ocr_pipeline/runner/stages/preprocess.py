from collections.abc import Callable
from pathlib import PurePosixPath

from ocr_pipeline.contracts import PageImage
from ocr_pipeline.runner.job import RunJob

PreprocessFunction = Callable[[bytes], bytes]


def identity(image_bytes: bytes) -> bytes:
    return image_bytes


PREPROCESS_FUNCTIONS: dict[str, PreprocessFunction] = {"identity": identity}


def resolve_preprocess_chain(function_names: tuple[str, ...]) -> list[PreprocessFunction]:
    unknown_names = [name for name in function_names if name not in PREPROCESS_FUNCTIONS]
    if unknown_names:
        msg = f"Unknown preprocess functions: {unknown_names}"
        raise ValueError(msg)
    return [PREPROCESS_FUNCTIONS[name] for name in function_names]


def run_preprocess(job: RunJob) -> None:
    """Apply the profile's function chain to every page. Already processed pages are skipped."""
    chain = resolve_preprocess_chain(job.profile.preprocess_chain)
    for page_ref in job.page_refs:
        suffix = PurePosixPath(page_ref.source_key).suffix
        image_key = f"{job.message.run_prefix}/preprocessed/{page_ref.page_id}{suffix}"
        if not job.storage.exists(image_key):
            image_bytes = job.storage.read_bytes(page_ref.source_key)
            for preprocess_function in chain:
                image_bytes = preprocess_function(image_bytes)
            job.storage.write_bytes(image_key, image_bytes)
        job.page_images.append(PageImage(page_id=page_ref.page_id, index=page_ref.index, image_key=image_key))
