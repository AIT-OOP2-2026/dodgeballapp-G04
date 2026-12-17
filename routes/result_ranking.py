from flask import Blueprint
from models import User, Result

result_ranking_bp = Blueprint('result_ranking', __name__)


@result_ranking_bp.app_context_processor
def inject_result_ranking():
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
                'name': user.name,
                'win_rate': win_rate
            })

    result_ranking.sort(
        key=lambda x: x['win_rate'],
        reverse=True
    )

    return {
        'top5': result_ranking[:5]
    }