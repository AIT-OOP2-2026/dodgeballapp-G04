from peewee import Model, ForeignKeyField
from .db import db
from .user import User

class Hit(Model):
    # 1人目のユーザー（〜が）
    thrower = ForeignKeyField(User, backref='throws')
    # 2人目のユーザー（〜に当たった）
    target = ForeignKeyField(User, backref='hits_taken')

    class Meta:
        database = db