from sqlalchemy import Column, Integer, String, Date, ForeignKey, Text, DateTime, func, Numeric, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100))
    email = Column(String(100), unique=True)
    password = Column(String(255))  # Хэшленген
    role = Column(String(20), default="user")

class Hotel(Base):
    __tablename__ = "hotels"
    hotel_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150))
    location = Column(String(150))
    rating = Column(Numeric(2,1), default=0.0)

class Room(Base):
    __tablename__ = "rooms"
    room_id = Column(Integer, primary_key=True, autoincrement=True)
    hotel_id = Column(Integer, ForeignKey("hotels.hotel_id"))
    room_type = Column(String(50))
    price = Column(Numeric(10,2), nullable=False)
    status = Column(String(20))

class Booking(Base):
    __tablename__ = "bookings"
    booking_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    room_id = Column(Integer, ForeignKey("rooms.room_id"))
    check_in = Column(Date)
    check_out = Column(Date)
    total_price = Column(Numeric(10,2), nullable=False)
    status = Column(String(20))

class Payment(Base):
    __tablename__ = "payments"
    payment_id = Column(Integer, primary_key=True, autoincrement=True)
    booking_id = Column(Integer, ForeignKey("bookings.booking_id"))
    amount = Column(Numeric(10,2), nullable=False)
    method = Column(String(50))
    status = Column(String(20))
    date = Column(Date, server_default=func.now())

class Review(Base):
    __tablename__ = "reviews"
    review_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    hotel_id = Column(Integer, ForeignKey("hotels.hotel_id"))
    rating = Column(Integer, CheckConstraint("rating BETWEEN 1 AND 5"))
    comment = Column(Text)
    created_at = Column(Date, server_default=func.now())