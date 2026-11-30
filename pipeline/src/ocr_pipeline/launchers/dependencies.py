from ocr_pipeline.adapters.local import LocalStorage, StorageProfileSource, StorageResultsSink
from ocr_pipeline.adapters.ports import ResultsSink, Storage
from ocr_pipeline.contracts import LLMClient, ProfileVersion
from ocr_pipeline.llm_gateway import EchoFieldsLLMClient, RetryingLLMClient
from ocr_pipeline.runner.runner import RunnerDependencies
from ocr_pipeline.settings import PipelineSettings


def build_storage(settings: PipelineSettings) -> Storage:
    if settings.STORAGE_BACKEND == "s3":
        from ocr_pipeline.adapters.aws import S3Storage

        if not settings.S3_BUCKET:
            msg = "PIPELINE_S3_BUCKET is required for the s3 storage backend"
            raise ValueError(msg)
        return S3Storage(settings.S3_BUCKET)
    return LocalStorage(settings.LOCAL_STORAGE_ROOT)


def build_llm_client_factory(settings: PipelineSettings):
    def create_llm_client(profile: ProfileVersion) -> LLMClient:
        if settings.LLM_PROVIDER == "fake":
            provider_client = EchoFieldsLLMClient(profile.fields)
        else:
            msg = f"LLM provider '{settings.LLM_PROVIDER}' has no adapter yet"
            raise NotImplementedError(msg)
        return RetryingLLMClient(provider_client, max_attempts=settings.LLM_MAX_ATTEMPTS)

    return create_llm_client


def build_results_sink(settings: PipelineSettings, storage: Storage) -> ResultsSink:
    if settings.RESULTS_BACKEND == "processing_api":
        from ocr_pipeline.adapters.processing_api import ProcessingApiResultsSink

        if not settings.PROCESSING_API_URL or settings.WORKER_TOKEN is None:
            msg = "PIPELINE_PROCESSING_API_URL and PIPELINE_WORKER_TOKEN are required for the processing_api backend"
            raise ValueError(msg)
        return ProcessingApiResultsSink(settings.PROCESSING_API_URL, settings.WORKER_TOKEN.get_secret_value())
    return StorageResultsSink(storage)


def build_dependencies(settings: PipelineSettings) -> RunnerDependencies:
    storage = build_storage(settings)
    return RunnerDependencies(
        storage=storage,
        profile_source=StorageProfileSource(storage),
        results_sink=build_results_sink(settings, storage),
        llm_client_factory=build_llm_client_factory(settings),
    )
