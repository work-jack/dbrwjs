import enum


class AcademyStatus(str, enum.Enum):
    ACTIVE = "active"
    PENDING = "pending"
    HIDDEN = "hidden"
    DELETED = "deleted"


class ReviewStatus(str, enum.Enum):
    VISIBLE = "visible"
    REPORTED = "reported"
    HIDDEN = "hidden"
    DELETED = "deleted"


class AcademySource(str, enum.Enum):
    CRAWLED = "crawled"
    MANUAL = "manual"
    BUSINESS_REQUEST = "business_request"


class OAuthProvider(str, enum.Enum):
    KAKAO = "kakao"
    NAVER = "naver"


class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"


class BusinessRequestType(str, enum.Enum):
    REGISTER = "register"
    EDIT = "edit"
    DELETE = "delete"


class BusinessRequestStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class BlogReviewStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class RecommendationStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


CATEGORY_SLUGS: list[str] = [
    "arts_sports",
    "language_dev",
    "korean",
    "math",
    "english",
    "coding",
    "science",
    "music",
    "art",
    "physical",
    "etc",
    "development_center",
    "play_class",
    "sensory",
    "infant_physical",
]
