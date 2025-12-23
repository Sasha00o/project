from sqlalchemy.orm import relationship
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class Users(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    email: Mapped[str] = mapped_column(nullable=False)
    hashed_password: Mapped[str] = mapped_column(nullable=False)

    bookings: Mapped['Bookings'] = relationship(back_populates='user')

    def __str__(self) -> str:
        return f"Пользователь {self.email}"
