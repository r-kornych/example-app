from app.core.exceptions import ConflictError


class ProjectNameTakenError(ConflictError):
    pass


class ProjectHasDependentDataError(ConflictError):
    pass
