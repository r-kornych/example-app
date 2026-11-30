from app.core.exceptions import BusinessError, ConflictError


class ReviewItemForUnknownPageError(BusinessError):
    pass


class RunNotAcceptingResultsError(ConflictError):
    pass


class ClosedReviewItemsWouldBeLostError(ConflictError):
    pass
