import os
from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv()

DB_HOST = os.getenv('PGHOST', 'localhost')
DB_PORT = int(os.getenv('PGPORT', '5432'))
DB_NAME = os.getenv('PGDATABASE')
DB_USER = os.getenv('PGUSER')
DB_PASSWORD = os.getenv('PGPASSWORD')
SECRET_KEY = os.getenv('SECRET_KEY')

# URL.create сам экранирует специальные символы в пароле
SQLALCHEMY_DATABASE_URI = URL.create(
    'postgresql+psycopg2',
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)