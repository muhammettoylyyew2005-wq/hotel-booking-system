from pydantic import BaseModel, EmailStr
from datetime import date
from typing import Optional

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserOut(BaseModel):
    user_id: int
    name: str
    email: EmailStr
    role: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class HotelOut(BaseModel):
    hotel_id: int
    name: str
    location: str
    rating: Optional[float]

    class Config:
        from_attributes = True

class RoomOut(BaseModel):
    room_id: int
    hotel_id: int
    room_type: str
    price: float
    status: str

    class Config:
        from_attributes = True

class BookingCreate(BaseModel):
    room_id: int
    check_in: date
    check_out: date

class BookingOut(BaseModel):
    booking_id: int
    room_id: int
    check_in: date
    check_out: date
    total_price: float
    status: str

    class Config:
        from_attributes = True