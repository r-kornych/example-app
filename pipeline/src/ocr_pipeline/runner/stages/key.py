from ocr_pipeline.contracts import FieldStatus, KeyedRecord, ReviewItem
from ocr_pipeline.runner.job import RunJob


def run_key(job: RunJob) -> None:
    """Turn stored readings into records and route uncertain fields to review. Never calls a provider."""
    threshold = job.profile.review_confidence_threshold
    for page_ref in job.page_refs:
        if page_ref.page_id in job.failures:
            continue
        reading = job.state.load_reading(page_ref.page_id)
        if reading is None:
            job.failures[page_ref.page_id] = "no reading for the pinned strategy and params"
            continue

        job.records.append(
            KeyedRecord(
                page_id=reading.page_id,
                values={name: field_reading.value for name, field_reading in reading.fields.items()},
                warnings=reading.warnings,
            )
        )
        for field_name, field_reading in reading.fields.items():
            if field_reading.status != FieldStatus.READ:
                reason = f"status {field_reading.status}"
            elif field_reading.confidence < threshold:
                reason = f"confidence below {threshold}"
            else:
                continue
            job.review_items.append(
                ReviewItem(
                    page_id=reading.page_id,
                    field_name=field_name,
                    reason=reason,
                    confidence=field_reading.confidence,
                )
            )
