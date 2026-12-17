from flask import Blueprint
from models import User, Result

result_ranking_bp = Blueprint('result_ranking', __name__)


# 全ユーザーの勝率ランキングを取得
def get_result_ranking():
    result_ranking = []

    for user in User.select():
        wins = Result.select().where(
            (Result.user == user) &
            (Result.outcome == 'win')
        ).count()

        losses = Result.select().where(
            (Result.user == user) &
            (Result.outcome == 'lose')
        ).count()

        total = wins + losses

        if total > 0:
            win_rate = round(wins / total * 100, 1)

            result_ranking.append({
                'user_id': user.id,
                'name': user.name,
                'wins': wins,
                'losses': losses,
                'win_rate': win_rate
            })

    # 勝率が高い順に並べる
    result_ranking.sort(
        key=lambda x: x['win_rate'],
        reverse=True
    )

    # 順位を付ける（同じ勝率なら同順位）
    rank = 0
    previous_rate = None

    for position, record in enumerate(result_ranking, start=1):
        if record['win_rate'] != previous_rate:
            rank = position

        record['rank'] = rank
        previous_rate = record['win_rate']

    return result_ranking


# HOME画面に勝率TOP5を渡す
@result_ranking_bp.app_context_processor
def inject_result_ranking():
    result_ranking = get_result_ranking()

    return {
        'top5': result_ranking[:5]
    }