from flask import Blueprint
from peewee import fn, JOIN
from models import User, Hit

hit_ranking_bp = Blueprint('hit_ranking', __name__)


def get_hit_ranking():
    """
    ユーザーIDごとの「当てた」回数を集計し、多い順にリストで返す
    """
    query = (
        User
        .select(
            User.id,
            User.name,
            fn.COUNT(Hit.id).alias('hit_count')
        )
        .join(
            Hit,
            JOIN.LEFT_OUTER,
            on=((User.id == Hit.thrower) & (Hit.action == '当てた'))
        )
        .group_by(User.id)
        .order_by(fn.COUNT(Hit.id).desc())
    )

    ranking = []
    for user in query:
        ranking.append({
            'user_id': user.id,
            'name': user.name,
            'hit_count': user.hit_count
        })
    return ranking


# HOME画面に当てた回数TOP5を渡す
@hit_ranking_bp.app_context_processor
def inject_hit_ranking():
    hit_ranking = get_hit_ranking()

    return {
        'hit_top5': hit_ranking[:5]
    }