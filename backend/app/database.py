from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session

from app.config import get_settings

settings = get_settings()

IS_SQLITE = settings.DATABASE_URL.startswith("sqlite")

# SQLite uchun maxsus sozlama, PostgreSQL uchun kerak emas
connect_args = {"check_same_thread": False, "timeout": 30} if IS_SQLITE else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    echo=settings.SQL_ECHO,   # SQL so'rovlarni ko'rish faqat kerak bo'lganda (.env: SQL_ECHO=true)
    pool_pre_ping=True,       # Uzilgan ulanish qayta tiklanadi (Production uchun muhim)
)

if IS_SQLITE:
    @event.listens_for(engine, "connect")
    def _sqlite_pragmas(dbapi_conn, _record):
        """
        SQLite sukut bo'yicha:
          - FOREIGN KEY ni tekshirmaydi (ondelete="SET NULL" ishlamaydi) -> yoqamiz
          - bir vaqtda yozishda "database is locked" beradi -> WAL va busy_timeout
        Ko'p kompyuter bir vaqtda ishlasa, PostgreSQL ga o'tish tavsiya etiladi.
        """
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.execute("PRAGMA journal_mode=WAL")
        cur.execute("PRAGMA busy_timeout=30000")
        cur.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Har bir so'rov uchun alohida DB sessiyasini taqdim etadi."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()