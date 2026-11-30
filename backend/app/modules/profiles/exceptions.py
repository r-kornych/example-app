from app.core.exceptions import ConflictError


class ProfileNameTakenError(ConflictError):
    pass


class ProfileInUseError(ConflictError):
    pass
