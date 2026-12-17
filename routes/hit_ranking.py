from flask import Blueprint, render_template
from peewee import fn, JOIN
from models import User, Hit

hit_ranking_bp = Blueprint('hit_ranking', __name__, url_prefix='/hits/ranking')


def get_hit_ranking():
    """
    ユーザーIDごとの「当てた」回数を集計し、回数の多い順にリストで返す関数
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

    # 扱いやすいように辞書のリストに変換して返す
    ranking = []
    for user in query:
        ranking.append({
            'user_id': user.id,
            'name': user.name,
            'hit_count': user.hit_count
        })
    return ranking


@hit_ranking_bp.route('/')
def show_ranking():
    ranking = get_hit_ranking()
    return render_template('hit_ranking.html', title='当てた回数ランキング', ranking=ranking)