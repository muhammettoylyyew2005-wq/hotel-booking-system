from app.database import SessionLocal
from app import crud, schemas
from datetime import date

db = SessionLocal()

# пользователь
user = schemas.UserCreate(name="Test User", email="test@example.com", password="123456")
if not crud.get_user_by_email(db, "test@example.com"):
    crud.create_user(db, user)

# отель и номер
from app.models import Hotel, Room
hotel = Hotel(name="Grand Ashgabat", location="Ashgabat", rating=4.5)
db.add(hotel)
db.commit()

room = Room(hotel_id=hotel.hotel_id, room_type="Deluxe", price=150.00)
db.add(room)
db.commit()
db.close()
print("Seed completed!")