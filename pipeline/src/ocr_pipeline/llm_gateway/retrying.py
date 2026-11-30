from ocr_pipeline.contracts import LLMClient, LLMRequest, LLMResponse


class ProviderError(Exception):
    def __init__(self, message: str, *, retryable: bool) -> None:
        super().__init__(message)
        self.retryable = retryable


class RetryingLLMClient:
    """Retries retryable provider errors a bounded number of times."""

    def __init__(self, inner: LLMClient, max_attempts: int) -> None:
        if max_attempts < 1:
            msg = "max_attempts must be at least 1"
            raise ValueError(msg)
        self.inner = inner
        self.max_attempts = max_attempts

    def complete(self, request: LLMRequest) -> LLMResponse:
        for attempt_number in range(1, self.max_attempts + 1):
            try:
                return self.inner.complete(request)
            except ProviderError as error:
                if not error.retryable or attempt_number == self.max_attempts:
                    raise
        msg = "unreachable"
        raise AssertionError(msg)
