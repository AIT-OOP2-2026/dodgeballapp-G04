from peewee import Model, ForeignKeyField, CharField
from .db import db
from .user import User


class Result(Model):
    user = ForeignKeyField(User, backref='results')
    outcome = CharField()

    class Meta:
        database = db