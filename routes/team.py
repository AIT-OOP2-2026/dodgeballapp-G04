from flask import Blueprint, request, redirect, url_for
from models import Result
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


# 勝ったチームを選んで全員分の勝敗をまとめて登録する
@team_bp.route('/teams/bulk-result', methods=['POST'])
def bulk_result():
    winner = request.form.get('winner')
    if winner not in ('1', '2'):
        return redirect(url_for('index'))

    team1, team2 = get_teams()
    winners, losers = (team1, team2) if winner == '1' else (team2, team1)

    for user in winners:
        Result.create(user=user['user_id'], outcome='win')
    for user in losers:
        Result.create(user=user['user_id'], outcome='lose')

    return redirect(url_for('index'))
