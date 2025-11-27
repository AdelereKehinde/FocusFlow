# copy tag
import os
from sqlalchemy import create_engine
from models import Base, User
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext

PWD_CTX = CryptContext(schemes=["bcrypt"], deprecated="auto")
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./todos.db")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

def init_db(admin_username="AdelereKehinde", admin_password="admin123"):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if not db.query(User).filter_by(username=admin_username).first():
        u = User(username=admin_username, password_hash=PWD_CTX.hash(admin_password), is_admin=True)
        db.add(u)
        db.commit()
        print("Created admin:", admin_username)
    else:
        print("Admin already exists")
    db.close()

if __name__ == "__main__":
    init_db()
