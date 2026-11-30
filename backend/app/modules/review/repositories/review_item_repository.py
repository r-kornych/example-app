from app.core.repository import SQLAlchemyRepository
from app.modules.review.models import ReviewItemModel


class ReviewItemRepository(SQLAlchemyRepository[ReviewItemModel]):
    model = ReviewItemModel
