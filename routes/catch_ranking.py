from flask import Blueprint
from peewee import fn, JOIN
from models import User, Hit

catch_ranking_bp = Blueprint('catch_ranking', __name__)


def get_catch_ranking():
    """
    ユーザーIDごとの「キャッチ」回数を集計し、多い順にリストで返す
    """
    query = (
        User
        .select(
            User.id,
            User.name,
            fn.COUNT(Hit.id).alias('catch_count')
        )
        .join(
            Hit,
            JOIN.LEFT_OUTER,
            on=((User.id == Hit.target) & (Hit.action == 'キャッチ'))
        )
        .group_by(User.id)
        .order_by(fn.COUNT(Hit.id).desc())
    )

    ranking = []
    for user in query:
        ranking.append({
            'user_id': user.id,
            'name': user.name,
            'catch_count': user.catch_count
        })
    return ranking


# HOME画面にキャッチ回数TOP5を渡す
@catch_ranking_bp.app_context_processor
def inject_catch_ranking():
    catch_ranking = get_catch_ranking()

    return {
        'catch_top5': catch_ranking[:5]
    }