from app.core.exceptions import ConflictError, NotFoundError


class PriceNotFoundError(NotFoundError):
    pass


class DuplicatePriceError(ConflictError):
    pass
