from flask import Blueprint, render_template, request, redirect, url_for
from models import Hit, User

hit_bp = Blueprint('hit', __name__, url_prefix='/hits')


@hit_bp.route('/')
def list():
    hits = Hit.select().order_by(Hit.id.desc())
    return render_template('hit_list.html', title='記録一覧', items=hits)


@hit_bp.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        thrower_id = request.form['thrower_id']
        target_id = request.form['target_id']
        action = request.form['action']
        Hit.create(thrower=thrower_id, target=target_id, action=action)
        return redirect(url_for('hit.list'))
    
    users = User.select()
    return render_template('hit_add.html', users=users)


@hit_bp.route('/edit/<int:hit_id>', methods=['GET', 'POST'])
def edit(hit_id):
    hit = Hit.get_or_none(Hit.id == hit_id)
    if not hit:
        return redirect(url_for('hit.list'))

    if request.method == 'POST':
        hit.thrower = request.form['thrower_id']
        hit.target = request.form['target_id']
        hit.action = request.form['action']
        hit.save()
        return redirect(url_for('hit.list'))

    users = User.select()
    return render_template('hit_edit.html', hit=hit, users=users)