from app.core.repository import SQLAlchemyRepository
from app.modules.projects.models import ProjectModel


class ProjectRepository(SQLAlchemyRepository[ProjectModel]):
    model = ProjectModel
