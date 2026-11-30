from app.core.repository import SQLAlchemyRepository
from app.modules.rolls.models import RunModel


class RunRepository(SQLAlchemyRepository[RunModel]):
    model = RunModel
