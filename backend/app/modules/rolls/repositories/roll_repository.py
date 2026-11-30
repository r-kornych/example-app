from app.core.repository import SQLAlchemyRepository
from app.modules.rolls.models import RollModel


class RollRepository(SQLAlchemyRepository[RollModel]):
    model = RollModel
