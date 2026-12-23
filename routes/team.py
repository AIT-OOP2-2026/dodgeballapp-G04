from flask import Blueprint
from .user import get_user_ranking_data

team_bp = Blueprint('team', __name__)


def get_teams():
    # 総合順位のデータを取得
    ranking_data = get_user_ranking_data()
    overall_ranking = ranking_data['overall_ranking']

    # 総合順位が高い順に並べる
    sorted_ranking = sorted(
        overall_ranking,
        key=lambda user: (user['rank'], user['user_id'])
    )

    team1 = []
    team2 = []

    # チームの振り分け順
    team_pattern = [1, 2, 2, 1]

    for i, user in enumerate(sorted_ranking):
        team_number = team_pattern[i % 4]

        if team_number == 1:
            team1.append(user)
        else:
            team2.append(user)

    return team1, team2


# HOME画面にチーム分けの結果を渡す
@team_bp.app_context_processor
def inject_teams():
    team1, team2 = get_teams()

    return {
        'team1': team1,
        'team2': team2
    }