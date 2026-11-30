from app.core.repository import SQLAlchemyRepository
from app.modules.rolls.models import RecordModel


class RecordRepository(SQLAlchemyRepository[RecordModel]):
    model = RecordModel
