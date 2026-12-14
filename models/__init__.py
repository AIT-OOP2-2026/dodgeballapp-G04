from peewee import SqliteDatabase
from .db import db
from .user import User
from .result import Result
from .hit import Order

MODELS = [
    User,
    Result,
    Order,
]

def initialize_database():
    db.connect()
    db.create_tables(MODELS, safe=True)
    db.close()