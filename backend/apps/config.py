import os
from datetime import timedelta
from dotenv import load_dotenv
import pathlib

# Load .env from the backend/ folder
load_dotenv(pathlib.Path(__file__).parent.parent / '.env')

class Config:
    SECRET_KEY                  = os.getenv('JWT_SECRET', 'folio-dev-secret')
    SQLALCHEMY_DATABASE_URI     = 'sqlite:///folio.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY              = os.getenv('JWT_SECRET', 'folio-dev-secret')
    JWT_ACCESS_TOKEN_EXPIRES    = timedelta(days=7)
    GROQ_API_KEY                = os.getenv('GROQ_API_KEY', '')

    # Celery / Redis
    CELERY_BROKER_URL       = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    CELERY_RESULT_BACKEND   = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

    # Mail
    MAIL_SERVER             = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT               = 587
    MAIL_USE_TLS            = True
    MAIL_USERNAME           = os.getenv('MAIL_USERNAME', '')
    MAIL_PASSWORD           = os.getenv('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER     = os.getenv('MAIL_USERNAME', 'noreply@folio.com')
