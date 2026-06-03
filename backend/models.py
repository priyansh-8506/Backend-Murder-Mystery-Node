from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional, List
from datetime import datetime
from enum import Enum
import uuid


class RoleEnum(str, Enum):
    USER = "user"
    ADMIN = "admin"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"


class OrderStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class PaymentGateway(str, Enum):
    STRIPE = "stripe"
    PAYPAL = "paypal"


# ============= USER MODELS =============

class UserBase(BaseModel):
    name: str
    email: EmailStr


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class User(UserBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    role: RoleEnum = RoleEnum.USER
    created_at: datetime = Field(default_factory=datetime.utcnow)


class UserInDB(User):
    password_hash: str


class UserResponse(User):
    pass


# ============= ROLE MODELS =============

class Role(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: RoleEnum
    description: str


# ============= GAME MODELS =============

class GameBase(BaseModel):
    title: str
    description: str
    price: float = Field(gt=0)
    cover_image: Optional[str] = None


class GameCreate(GameBase):
    pdf_file_key: Optional[str] = None


class GameUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    cover_image: Optional[str] = None
    pdf_file_key: Optional[str] = None


class Game(GameBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    pdf_file_key: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class GameResponse(Game):
    pass


# ============= PDF FILE MODELS =============

class PDFFileBase(BaseModel):
    file_name: str
    file_key: str


class PDFFileCreate(PDFFileBase):
    file_url: Optional[str] = None


class PDFFile(PDFFileBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    file_url: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============= ORDER MODELS =============

class OrderItemBase(BaseModel):
    game_id: str
    price: float


class OrderItemCreate(OrderItemBase):
    pass


class OrderItem(OrderItemBase):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    order_id: str


class OrderCreate(BaseModel):
    game_ids: List[str]


class Order(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    total_amount: float
    payment_status: PaymentStatus = PaymentStatus.PENDING
    order_status: OrderStatus = OrderStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.utcnow)


class OrderResponse(Order):
    items: List[OrderItem] = []


# ============= PAYMENT MODELS =============

class PaymentCreate(BaseModel):
    order_id: str
    gateway: PaymentGateway


class Payment(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    order_id: str
    gateway: PaymentGateway
    transaction_id: Optional[str] = None
    amount: float
    status: PaymentStatus = PaymentStatus.PENDING
    paid_at: Optional[datetime] = None


class PaymentIntentResponse(BaseModel):
    client_secret: str
    payment_id: str
    amount: float


# ============= PDF ACCESS LOG MODELS =============

class PDFAccessLog(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    order_id: str
    game_id: str
    user_id: str
    accessed_at: datetime = Field(default_factory=datetime.utcnow)
    ip_address: Optional[str] = None


# ============= AUTH MODELS =============

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[str] = None
    email: Optional[str] = None
    role: Optional[RoleEnum] = None
