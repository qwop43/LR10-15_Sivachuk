from sqlalchemy import String, Text, Integer, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column
from database.base import Base, TimestampMixin, SoftDeleteMixin

class CatFact(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "cat_facts"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    fact: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(100), default="external")
    length: Mapped[int] = mapped_column(Integer, default=0)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=True)  # Виправлено назву
    likes: Mapped[int] = mapped_column(Integer, default=0)

    def __repr__(self):
        return f"<CatFact(id={self.id}, fact='{self.fact[:50]}...')>"