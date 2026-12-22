from enum import Enum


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
