from app.core.repository import SQLAlchemyRepository
from app.modules.profiles.models import ProfileModel


class ProfileRepository(SQLAlchemyRepository[ProfileModel]):
    model = ProfileModel
