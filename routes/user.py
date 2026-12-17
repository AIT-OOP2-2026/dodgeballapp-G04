from flask import Blueprint, render_template, request, redirect, url_for
from models import User, Result, Hit

# Blueprintの作成
user_bp = Blueprint('user', __name__, url_prefix='/users')

def _calc_ranks(values_by_user, reverse=True):
    """{user_id: 値(またはNone)} から {user_id: 順位(またはNone)} を返す（同率は同順位）"""
    scored = [(uid, v) for uid, v in values_by_user.items() if v is not None]
    scored.sort(key=lambda x: x[1], reverse=reverse)

    ranks = {uid: None for uid in values_by_user}
    prev_val = None
    prev_rank = 0
    for i, (uid, val) in enumerate(scored, start=1):
        if val != prev_val:
            prev_rank = i
            prev_val = val
        ranks[uid] = prev_rank
    return ranks


def _rank_to_radar_score(rank, total_count):
    """1位=100（端）、最下位=0（中心）に変換する"""
    if rank is None:
        return 0.0
    if total_count <= 1:
        return 100.0
    return round((total_count - rank) / (total_count - 1) * 100, 1)


@user_bp.route('/')
def list():
    
    # データ取得
    users = User.select()

    return render_template('user_list.html', title='ユーザー一覧', items=users)


@user_bp.route('/add', methods=['GET', 'POST'])
def add():
    
    if request.method == 'POST':
        name = request.form['name']
        User.create(name=name)
        return redirect(url_for('user.list'))
    
    return render_template('user_add.html')


@user_bp.route('/edit/<int:user_id>', methods=['GET', 'POST'])
def edit(user_id):
    user = User.get_or_none(User.id == user_id)
    if not user:
        return redirect(url_for('user.list'))

    if request.method == 'POST':
        user.name = request.form['name']
        user.save()
        return redirect(url_for('user.list'))

    return render_template('user_edit.html', user=user)

@user_bp.route('/personal/<int:user_id>')
def personal(user_id):
    user = User.get_or_none(User.id == user_id)
    if not user:
        return redirect(url_for('user.list'))

    user_ids = [u.id for u in User.select()]
    total_users = len(user_ids)

    wins = {uid: 0 for uid in user_ids}
    losses = {uid: 0 for uid in user_ids}
    hit_given = {uid: 0 for uid in user_ids}
    catches = {uid: 0 for uid in user_ids}
    hit_taken = {uid: 0 for uid in user_ids}

    for r in Result.select():
        if r.user_id not in wins:
            continue
        if r.outcome == 'win':
            wins[r.user_id] += 1
        elif r.outcome == 'lose':
            losses[r.user_id] += 1

    # ※ models.py のフィールド名・値に合わせて action / 'hit' / 'catch' を調整
    for h in Hit.select():
        if h.action == '当てた':
            if h.thrower_id in hit_given:
                hit_given[h.thrower_id] += 1
            if h.target_id in hit_taken:
                hit_taken[h.target_id] += 1
        elif h.action == 'キャッチ':
            if h.target_id in catches:
                catches[h.target_id] += 1

    win_rates = {}
    for uid in user_ids:
        total = wins[uid] + losses[uid]
        win_rates[uid] = round(wins[uid] / total * 100, 1) if total > 0 else None

    win_rate_ranks = _calc_ranks(win_rates, reverse=True)
    hit_given_ranks = _calc_ranks(hit_given, reverse=True)
    catch_ranks = _calc_ranks(catches, reverse=True)
    hit_taken_ranks = _calc_ranks(hit_taken, reverse=False)  # 少ない方が1位

    win_rate_total = sum(1 for v in win_rates.values() if v is not None)

    # 総合順位（4項目の順位の和。小さいほど優秀）
    # ※ 0戦で勝率が None のユーザーは総合順位の対象外（None）
    overall_scores = {}
    for uid in user_ids:
        r_list = [
            win_rate_ranks[uid],
            hit_given_ranks[uid],
            catch_ranks[uid],
            hit_taken_ranks[uid],
        ]
        overall_scores[uid] = None if None in r_list else sum(r_list)

    overall_ranks = _calc_ranks(overall_scores, reverse=False)
    overall_total = sum(1 for v in overall_scores.values() if v is not None)

    uid = user.id
    stats = {
        'wins': wins[uid],
        'losses': losses[uid],
        'total': wins[uid] + losses[uid],
        'win_rate': win_rates[uid],
        'win_rate_ranking': win_rate_ranks[uid],
        'win_rate_total': win_rate_total,
        'hit_given': hit_given[uid],
        'hit_given_ranking': hit_given_ranks[uid],
        'catch': catches[uid],
        'catch_ranking': catch_ranks[uid],
        'hit_taken': hit_taken[uid],
        'hit_taken_ranking': hit_taken_ranks[uid],
        'total_users': total_users,
        'ranking_sum': overall_scores[uid],
        'avg_ranking': round(overall_scores[uid] / 4, 2) if overall_scores[uid] is not None else None,
        'overall_ranking': overall_ranks[uid],
        'overall_total': overall_total,
    }

    # レーダーチャート用データ
    items = [
        ('勝率', stats['win_rate_ranking'], win_rate_total),
        ('当てた', stats['hit_given_ranking'], total_users),
        ('キャッチ', stats['catch_ranking'], total_users),
        ('当たった回数', stats['hit_taken_ranking'], total_users),
    ]
    radar = {
        'labels': [
            f'{name} ({rank}位)' if rank is not None else f'{name} (なし)'
            for name, rank, _ in items
        ],
        'scores': [_rank_to_radar_score(rank, count) for _, rank, count in items],
        'tooltips': [
            f'{name}: {rank}位 / {count}人' if rank is not None else f'{name}: データなし'
            for name, rank, count in items
        ],
    }

    return render_template('user_personal.html', user=user, stats=stats, radar=radar)