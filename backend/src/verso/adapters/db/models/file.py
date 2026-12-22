from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import JSON, Enum, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .enums import Role

if TYPE_CHECKING:
    from .asset import Asset


class File(Base):
    __tablename__ = "files"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("assets.id"), nullable=False)
    asset: Mapped["Asset"] = relationship(back_populates="files", foreign_keys=[asset_id])
    role: Mapped[Role] = mapped_column(Enum(Role), nullable=False)
    derived_from_file_id: Mapped[int | None] = mapped_column(ForeignKey("files.id"), nullable=True)
    derived_from_file: Mapped["File | None"] = relationship("File", remote_side="File.id")
    path: Mapped[str] = mapped_column(nullable=False)
    original_filename: Mapped[str] = mapped_column(nullable=False)
    size: Mapped[int] = mapped_column(nullable=False)
    modified_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now(), onupdate=func.now())
    sha256: Mapped[str | None] = mapped_column(nullable=True)
    perceptual_hash: Mapped[str | None] = mapped_column(nullable=True)
    mime_type: Mapped[str | None] = mapped_column(nullable=True)
    width: Mapped[int | None] = mapped_column(nullable=True)
    height: Mapped[int | None] = mapped_column(nullable=True)
    orientation: Mapped[int | None] = mapped_column(nullable=True)
    raw_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    metadata_written_at: Mapped[datetime | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now(), onupdate=func.now())
    deleted_at: Mapped[datetime | None] = mapped_column(nullable=True)
