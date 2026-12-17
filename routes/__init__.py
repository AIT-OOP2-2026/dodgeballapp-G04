from .user import user_bp
from .result import result_bp
from .hit import hit_bp
from .result_ranking import result_ranking_bp
from .hit_ranking import hit_ranking_bp
from .catch_ranking import catch_ranking_bp

blueprints = [
    user_bp,
    result_bp,
    hit_bp,
    result_ranking_bp,
    hit_ranking_bp,
    catch_ranking_bp
]