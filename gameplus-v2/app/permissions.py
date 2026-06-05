"""Permisiuni centralizate pentru sistemul de roluri.

Ierarhie: user (0) < creator (1) < moderator (2) < admin (3).
Importabil oriunde fără a crea importuri circulare (importă modelele lazy).
"""
from functools import wraps
from flask import abort
from flask_login import current_user


def role_required(min_role):
    """Decorator: blochează accesul dacă utilizatorul are rolul sub `min_role`."""
    from app.models import User
    threshold = User.ROLE_LEVELS.get(min_role, 99)

    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role_level < threshold:
                abort(403)
            return f(*args, **kwargs)
        return wrapped
    return decorator


def can_manage_tournament(user, tournament):
    """True dacă user poate gestiona turneul: creatorul lui, orice moderator+,
    sau staff alocat (TournamentStaff). Înlocuiește verificările inline vechi."""
    if not getattr(user, 'is_authenticated', False):
        return False
    if user.is_moderator or user.id == tournament.created_by:
        return True
    from app.models import TournamentStaff
    return TournamentStaff.query.filter_by(
        tournament_id=tournament.id, user_id=user.id).first() is not None
