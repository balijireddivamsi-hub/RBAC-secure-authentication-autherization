from sqlalchemy import String, Integer, Boolean, DateTime, Identity
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy.sql import func

from app.database.base import Base

class User(Base):
    __tablename__ = 'users'

    user_id: Mapped[int] = mapped_column(
        Integer,
        Identity(start=1001,increment=1),
        primary_key=True
    )
    user_name: Mapped[str] = mapped_column(
        String(35),
        nullable=False
    )
    email: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="user",
        server_default="user"
    )

    failed_login_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0"
    )
    locked_until: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    last_failed_login_at: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

