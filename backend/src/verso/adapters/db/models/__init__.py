# Import every model here: SQLAlchemy only registers a table once its class is imported,
# and string references like relationship("Asset") resolve through this registry.
# Import models from this package, not from the individual files.
from .asset import Asset
from .base import Base
from .enums import DatePrecision, MediaType, Role, SourceMedium
from .file import File

__all__ = ["Asset", "Base", "DatePrecision", "File", "MediaType", "Role", "SourceMedium"]
