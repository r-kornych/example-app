from app.core.exceptions import BusinessError, ConflictError


class RollNameTakenError(ConflictError):
    pass


class ProfileOfAnotherProjectError(BusinessError):
    pass


class InvalidRunTransitionError(ConflictError):
    pass
