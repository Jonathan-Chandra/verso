from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base
from .enums import DatePrecision, MediaType, SourceMedium

if TYPE_CHECKING:
    from .file import File


class Asset(Base):
    __tablename__ = "assets"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    media_type: Mapped[MediaType] = mapped_column(Enum(MediaType), nullable=False)
    title: Mapped[str] = mapped_column(nullable=False)
    description : Mapped[str | None] = mapped_column(nullable=True)
    taken_start: Mapped[str | None] = mapped_column(nullable=True)
    taken_end: Mapped[str | None] = mapped_column(nullable=True)
    date_precision: Mapped[DatePrecision | None] = mapped_column(Enum(DatePrecision), nullable=True)
    source_medium: Mapped[SourceMedium | None] = mapped_column(Enum(SourceMedium), nullable=True)
    # assets -> files while files -> assets: a cycle. use_alter tells SQLAlchemy to create this
    # constraint after both tables exist; it needs a name.
    primary_file_id: Mapped[int | None] = mapped_column(
        ForeignKey("files.id", use_alter=True, name="fk_assets_primary_file_id")
    )
    # Two FK paths now join assets and files, so say which one this follows. post_update saves
    # the asset first with primary_file_id NULL, then sets it once the file has an id.
    primary_file: Mapped["File | None"] = relationship(
        foreign_keys=[primary_file_id], post_update=True
    )
    # Reverse of File.asset: every file whose asset_id points here. No column of its own. The FK
    # is a string because File is only imported for type checking in this module.
    files: Mapped[list["File"]] = relationship(
        back_populates="asset", foreign_keys="File.asset_id"
    )
    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now(), onupdate=func.now())
    deleted_at: Mapped[datetime | None] = mapped_column(nullable=True)
