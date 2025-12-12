from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import date
from .models import User, Hotel, Room, Booking, Payment
from .schemas import UserCreate, BookingCreate
from .dependencies import get_password_hash

# USER
def create_user(db: Session, user: UserCreate):
    hashed = get_password_hash(user.password)
    db_user = User(name=user.name, email=user.email, password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

# HOTEL & ROOM
def get_hotels(db: Session, city: str, check_in: date, check_out: date):
    return db.query(Hotel).filter(Hotel.location.ilike(f"%{city}%")).all()

def get_available_rooms(db: Session, hotel_id: int, check_in: date, check_out: date):
    # уже забронированные номера в этот период
    booked_room_ids = db.query(Booking.room_id).filter(
        and_(
            Booking.check_out > check_in,
            Booking.check_in < check_out,
            Booking.status != "cancelled"
        )
    ).subquery()

    return db.query(Room).filter(
        Room.hotel_id == hotel_id,
        Room.status == "available",
        Room.room_id.notin_(booked_room_ids)
    ).all()

# BOOKING
def create_booking(db: Session, booking: BookingCreate, user_id: int, total_price: float):
    db_booking = Booking(
        user_id=user_id,
        room_id=booking.room_id,
        check_in=booking.check_in,
        check_out=booking.check_out,
        total_price=total_price,
        status="pending"
    )
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking

def confirm_payment(db: Session, booking_id: int):
    booking = db.query(Booking).filter(Booking.booking_id == booking_id).first()
    if booking:
        booking.status = "confirmed"
        # блокируем номер
        room = db.query(Room).filter(Room.room_id == booking.room_id).first()
        if room:
            room.status = "booked"
        db.commit()
    return booking