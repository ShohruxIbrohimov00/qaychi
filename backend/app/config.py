from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_SECRET_KEY = "your-super-secret-key-change-in-production"
DEFAULT_ADMIN_PASSWORD = "Admin123!"


class Settings(BaseSettings):
    # Ma'lumotlar bazasi (PostgreSQL uchun: postgresql://user:pass@localhost/dbname)
    DATABASE_URL: str = "sqlite:///./app.db"

    # Xavfsizlik
    SECRET_KEY: str = DEFAULT_SECRET_KEY
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440            # 24 soat (oddiy foydalanuvchilar)
    KIOSK_TOKEN_EXPIRE_MINUTES: int = 129600           # 90 kun (kiosk kompyuterlari har kuni qayta kirmasligi uchun)

    # Frontend uchun ruxsat berilgan manzillar
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # Admin panel uchun superadmin (bazada yo'qda kirish uchun)
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = DEFAULT_ADMIN_PASSWORD

    # Taksirovka (MS SQL) ulanishi
    MSSQL_SERVER: str = ""
    MSSQL_USER: str = ""
    MSSQL_PASSWORD: str = ""

    # Reglament hujjatini AI (Google Gemini) bilan tahlil qilish. Kalit bo'sh bo'lsa funksiya o'chiq.
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_PROXY: str = ""                              # masalan http://10.0.0.1:3128 (bo'sh — HTTPS_PROXY yoki to'g'ridan-to'g'ri)
    AI_IMPORT_DAILY_LIMIT: int = 30                     # bitta foydalanuvchi uchun kunlik tahlillar soni
    AI_IMPORT_MAX_MB: int = 15                          # yuklanadigan fayl hajmi chegarasi
    # Moto-soat avto-sinxronizatsiyasi (08:30 / 20:30). Server bir nechta worker
    # (uvicorn --workers N) bilan ishlasa, faqat BITTA jarayonda True bo'lishi kerak.
    SCHEDULER_ENABLED: bool = True

    # Bazaning avtomatik zaxirasi (har kuni 03:00, faqat SQLite). Nisbiy yo'l backend papkasiga nisbatan.
    BACKUP_DIR: str = "backups"
    BACKUP_KEEP_COUNT: int = 14

    # Log fayli (aylanib yoziladi: 10 MB x 5 fayl). Bo'sh bo'lsa faqat konsolga.
    LOG_FILE: str = "logs/app.log"

    # Environment (development yoki production)
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    SQL_ECHO: bool = False                              # SQL so'rovlarni logga chiqarish (juda ko'p log beradi)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.strip().lower() == "production"

    def production_problems(self) -> list[str]:
        """JIDDIY xavfsizlik muammolari: production da server ishga tushmaydi."""
        problems: list[str] = []
        if self.SECRET_KEY == DEFAULT_SECRET_KEY:
            problems.append("SECRET_KEY o'zgartirilmagan (.env da uzun tasodifiy kalit qo'ying)")
        if self.ADMIN_PASSWORD == DEFAULT_ADMIN_PASSWORD:
            problems.append("ADMIN_PASSWORD standart qiymatda (admin panelga hamma kira oladi)")
        return problems

    def production_warnings(self) -> list[str]:
        """Ogohlantirishlar: server ishlaydi, lekin tuzatish tavsiya etiladi."""
        warnings: list[str] = []
        if self.DEBUG:
            warnings.append("DEBUG=True (production da False qiling)")
        if self.DATABASE_URL.startswith("sqlite"):
            warnings.append("SQLite ishlatilmoqda: ko'p kompyuter bir vaqtda yozsa 'database is locked' chiqishi mumkin, PostgreSQL tavsiya etiladi")
        origins = [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]
        if origins and all("localhost" in o or "127.0.0.1" in o for o in origins):
            warnings.append("ALLOWED_ORIGINS faqat localhost: server manzilini ham qo'shing")
        return warnings


@lru_cache
def get_settings() -> Settings:
    return Settings()