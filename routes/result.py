from flask import Blueprint, render_template, request, redirect, url_for
from models import Result, User

# Blueprintの作成
result_bp = Blueprint('result', __name__, url_prefix='/results')


@result_bp.route('/')
def list():
    results = Result.select()
    return render_template('result_list.html', title='勝敗一覧', items=results)


@result_bp.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        user_id = request.form['user_id']
        outcome = request.form['outcome']

        Result.create(user=user_id, outcome=outcome)
        return redirect(url_for('result.list'))

    users = User.select()
    return render_template('result_add.html', users=users)


@result_bp.route('/edit/<int:result_id>', methods=['GET', 'POST'])
def edit(result_id):
    record = Result.get_or_none(Result.id == result_id)
    if not record:
        return redirect(url_for('result.list'))

    if request.method == 'POST':
        record.user = request.form['user_id']
        record.outcome = request.form['outcome']
        record.save()
        return redirect(url_for('result.list'))

    users = User.select()
    return render_template('result_edit.html', record=record, users=users)