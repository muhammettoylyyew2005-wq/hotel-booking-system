from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from app import schemas, crud, dependencies
from app.database import get_db

router = APIRouter()

# 1. Регистрация
@router.post("/auth/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    if crud.get_user_by_email(db, user.email):
        raise HTTPException(400, "Email already registered")
    return crud.create_user(db, user)

# 2. Логин
@router.post("/auth/login", response_model=schemas.Token)
def login(email: str, password: str, db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email)
    if not user or not dependencies.verify_password(password, user.password):
        raise HTTPException(401, "Invalid credentials")
    token = dependencies.create_access_token({"sub": str(user.user_id)})
    return {"access_token": token, "token_type": "bearer"}

# 3. Поиск отелей
@router.get("/hotels")
def search_hotels(city: str, check_in: date, check_out: date, guests: int = 2, db: Session = Depends(get_db)):
    return crud.get_hotels(db, city, check_in, check_out)

# 4. Доступные номера
@router.get("/hotels/{hotel_id}/rooms")
def get_rooms(hotel_id: int, check_in: date, check_out: date, db: Session = Depends(get_db)):
    rooms = crud.get_available_rooms(db, hotel_id, check_in, check_out)
    return rooms

# 5. Создать бронирование
@router.post("/bookings", response_model=schemas.BookingOut)
def create_booking(booking: schemas.BookingCreate, current_user=Depends(dependencies.get_current_user), db: Session = Depends(get_db)):
    # простая цена: (check_out - check_in).days * room.price
    room = db.query(Room).filter(Room.room_id == booking.room_id).first()
    if not room:
        raise HTTPException(404, "Room not found")
    days = (booking.check_out - booking.check_in).days
    total = days * float(room.price)
    return crud.create_booking(db, booking, current_user.user_id, total)

# 6. Оплата (mock)
@router.post("/bookings/{booking_id}/pay")
def pay_booking(booking_id: int, current_user=Depends(dependencies.get_current_user), db: Session = Depends(get_db)):
    import httpx
    # отправляем в mock-сервис (httpbin всегда 200 возвращает)
    r = httpx.post("http://mock:80/post", json={"booking_id": booking_id, "amount": 999})
    if r.status_code == 200:
        booking = crud.confirm_payment(db, booking_id)
        return {"status": "paid", "booking": booking}
    raise HTTPException(502, "Payment gateway error")

# 7. Отмена
@router.post("/bookings/{booking_id}/cancel")
def cancel_booking(booking_id: int, current_user=Depends(dependencies.get_current_user), db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.booking_id == booking_id, Booking.user_id == current_user.user_id).first()
    if not booking:
        raise HTTPException(404, "Booking not found")
    booking.status = "cancelled"
    room = db.query(Room).filter(Room.room_id == booking.room_id).first()
    if room:
        room.status = "available"
    db.commit()
    return {"status": "cancelled"}