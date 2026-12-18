from datetime import datetime

from sqlalchemy import Enum, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class MediaType(Enum):
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    DOCUMENT = "document"
    OTHER = "other"

class Role(Enum):
    FRONT = "front"
    BACK = "back"
    ENHANCED = "enhanced"
    UPSCALED = "upscaled"
    COLOR_CORRECTED = "color_corrected"
    
class SourceMedium(Enum):
    CAMERA = "camera"
    SCANNER = "scanner"
    SCREEN_CAPTURE = "screen_capture"
    DOWNLOAD = "download"
    OTHER = "other"
    PRINT = "print"
    NEGATIVE = "negative"
    ANALOG_VIDEO = "analog_video"
    CAMCORDER = "camcorder"
    
class DatePrecision(Enum):
    EXACT = "exact"
    YEAR = "year"
    DAY = "day"
    MONTH = "month"
    DECADE = "decade"
    UNKNOWN = "unknown"
    
class Base(DeclarativeBase):
    pass


class Asset(Base):
    __tablename__ = "assets"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    media_type: Mapped[MediaType] = mapped_column(Enum(MediaType), nullable=False)
    title: Mapped[str] = mapped_column(nullable=False)
    description : Mapped[str] = mapped_column(nullable=True)
    taken_start: Mapped[str] = mapped_column(nullable=True)
    taken_end: Mapped[str] = mapped_column(nullable=True)
    date_precision: Mapped[DatePrecision] = mapped_column(Enum(DatePrecision), nullable=True)
    source_medium: Mapped[SourceMedium] = mapped_column(Enum(SourceMedium), nullable=True)
    primary_file_id: Mapped[int] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now(), onupdate=func.now())
    deleted_at: Mapped[datetime] = mapped_column(nullable=True)

class File(Base):
    __tablename__ = "files"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    asset_id: Mapped[int] = mapped_column(nullable=False)
    role: Mapped[Role] = mapped_column(Enum(Role), nullable=False)
    derived_from_file_id: Mapped[int] = mapped_column(nullable=True)
    path: Mapped[str] = mapped_column(nullable=False)
    original_filename: Mapped[str] = mapped_column(nullable=False)
    size: Mapped[int] = mapped_column(nullable=False)
    modified_at: Mapped[datetime] = mapped_column(nullable=False, server_default=func.now(), onupdate=func.now())
    sha256: Mapped[str] = mapped_column(nullable=False)
    perceptual_hash: Mapped[str] = mapped_column(nullable=True)
    mime_type: Mapped[str] = mapped_column(nullable=False)
    width: Mapped[int] = mapped_column(nullable=True)
    height: Mapped[int] = mapped_column(nullable=True)
    orientation: Mapped[int] = mapped_column(nullable=True)
    raw_metadata: Mapped[dict] = mapped_column(nullable=True)
    metadata_written_at: Mapped[datetime] = mapped_column(nullable=True)