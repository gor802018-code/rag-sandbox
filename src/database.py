from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.core.config import  settings

engine = create_engine(settings.DATABASE_URL)
# Создаем движок (engine) для подключения к БД

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine)
# Создаем фабрику сессий (через них мы будем делать запросы)
# Каждый раз, когда мы делаем SessionLocal(),
# мы получаем новую сессию (как будто открываем новое окно в базу).
# autocommit=False — мы сами управляем транзакциями.
# autoflush=False — мы сами решаем, когда отправлять данные.
# bind=engine — говорим сессии, через какой движок работать.