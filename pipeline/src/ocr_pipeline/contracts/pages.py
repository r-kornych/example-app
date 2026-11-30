from pydantic import BaseModel


class PageRef(BaseModel):
    """A page found in the roll source, before any processing."""

    page_id: str
    index: int
    source_key: str


class PageImage(BaseModel):
    """A preprocessed page image stored in the run prefix."""

    page_id: str
    index: int
    image_key: str
