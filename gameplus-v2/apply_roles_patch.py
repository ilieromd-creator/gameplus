"""Aplica sistemul de roluri (user < creator < moderator < admin) peste proiect.

Idempotent: ruleaza-l de cate ori vrei. Raporteaza OK / SKIP / FAIL per pas.
Ruleaza din RADACINA proiectului (acolo unde e folderul app/):

    python apply_roles_patch.py

Ce face:
  - app/models.py            : coloana `role` + proprietati (role_level, is_moderator, can_create_tournament, set_role)
  - app/permissions.py       : (fisier nou) role_required + can_manage_tournament
  - scripts/add_user_role.py : (fisier nou) migrarea DB
  - app/tournaments/routes.py: gate creare turnee (creator+) + management pentru moderatori
  - app/admin/routes.py      : ruta set_user_role (admin) + ban/rapoarte/anunturi pentru moderatori
  - app/templates/admin/users.html : dropdown de rol + vizibilitate pe nivel

Dupa rulare: ruleaza migrarea -> python scripts/add_user_role.py , apoi restart.
"""
import os
import re

OK, SKIP, FAIL = [], [], []


def edit(path, fn):
    if not os.path.exists(path):
        FAIL.append(f"{path} (lipseste)")
        return
    with open(path, encoding='utf-8') as f:
        src = f.read()
    try:
        new, status = fn(src)
    except Exception as e:  # noqa
        FAIL.append(f"{path}: {e}")
        return
    if status == 'skip':
        SKIP.append(path)
        return
    if new and new != src:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new)
        OK.append(path)
    else:
        SKIP.append(path)


def write_new(path, content):
    if os.path.exists(path):
        SKIP.append(path + " (exista deja)")
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    OK.append(path + " (nou)")


# ----------------------------------------------------------------- models.py
ROLE_BLOCK = '''
    role          = db.Column(db.String(20), default='user', nullable=False)  # user < creator < moderator < admin

    ROLE_LEVELS = {'user': 0, 'creator': 1, 'moderator': 2, 'admin': 3}
    ROLE_LABELS = {'user': 'Utilizator', 'creator': 'Creator turnee',
                   'moderator': 'Moderator', 'admin': 'Administrator'}

    @property
    def role_level(self):
        lvl = self.ROLE_LEVELS.get(self.role or 'user', 0)
        if self.is_admin:
            lvl = max(lvl, self.ROLE_LEVELS['admin'])
        return lvl

    @property
    def is_moderator(self):
        return self.role_level >= self.ROLE_LEVELS['moderator']

    @property
    def can_create_tournament(self):
        return self.role_level >= self.ROLE_LEVELS['creator']

    @property
    def role_label(self):
        if self.is_admin and (self.role or 'user') != 'admin':
            return self.ROLE_LABELS['admin']
        return self.ROLE_LABELS.get(self.role or 'user', 'Utilizator')

    def set_role(self, new_role):
        if new_role not in self.ROLE_LEVELS:
            new_role = 'user'
        self.role = new_role
        self.is_admin = (new_role == 'admin')
'''


def patch_models(s):
    if 'def set_role' in s:
        return s, 'skip'
    m = re.search(r'^([ \t]*)is_banned\s*=\s*db\.Column\([^\n]*\)[ \t]*$', s, re.M)
    if not m:
        raise RuntimeError("nu am gasit coloana is_banned (anchor)")
    end = m.end()
    return s[:end] + '\n' + ROLE_BLOCK.rstrip('\n') + s[end:], 'ok'


# ------------------------------------------------------------ tournaments/routes.py
def patch_tournaments(s):
    changed = False
    if 'from app.permissions import can_manage_tournament' not in s:
        anchors = ['from app.tournaments.utils import save_tournament_file',
                   'from app import db']
        for a in anchors:
            if a in s:
                s = s.replace(a, a + '\nfrom app.permissions import can_manage_tournament', 1)
                changed = True
                break
    # creation gates
    if 'can_create_tournament' not in s:
        s2 = re.sub(r'(def create\(\):\s*\n)(\s*)(return render_template\([\'"]tournaments/select_game\.html)',
                    r'\1\2if not current_user.can_create_tournament:\n\2    abort(403)\n\2\3', s, count=1)
        s2 = re.sub(r'(def create_game\(game\):\s*\n)',
                    r'\1    if not current_user.can_create_tournament:\n        abort(403)\n', s2, count=1)
        if s2 != s:
            s, changed = s2, True
    # permission checks
    if 'current_user.is_admin or current_user.id == t.created_by' in s:
        s = s.replace('current_user.is_admin or current_user.id == t.created_by',
                      'can_manage_tournament(current_user, t)')
        changed = True
    if 'current_user.is_admin or current_user.id == m.tournament.created_by' in s:
        s = s.replace('current_user.is_admin or current_user.id == m.tournament.created_by',
                      'current_user.is_moderator or current_user.id == m.tournament.created_by')
        changed = True
    return s, ('ok' if changed else 'skip')


# ------------------------------------------------------------------ admin/routes.py
SET_ROLE_ROUTE = """@admin.route('/user/<int:uid>/role', methods=['POST'])
@login_required
@admin_required
def set_user_role(uid):
    user = User.query.get_or_404(uid)
    if user.id == current_user.id:
        flash('Nu iti poti schimba propriul rol!', 'danger')
        return redirect(url_for('admin.list_users'))
    user.set_role(request.form.get('role', 'user'))
    db.session.commit()
    flash(f'{user.username} -> {user.role_label}', 'success')
    return redirect(url_for('admin.list_users'))


"""


def patch_admin(s):
    changed = False
    if 'from app.permissions import role_required' not in s:
        if 'from app.games_config import GAMES' in s:
            s = s.replace('from app.games_config import GAMES',
                          'from app.games_config import GAMES\nfrom app.permissions import role_required', 1)
            changed = True
    if 'def set_user_role' not in s:
        anchor = "@admin.route('/user/<int:uid>/toggle-ban', methods=['POST'])"
        if anchor in s:
            s = s.replace(anchor, SET_ROLE_ROUTE + anchor, 1)
            changed = True
    for func in ['list_users', 'toggle_ban', 'list_reports', 'resolve_report', 'edit_announcement']:
        s2 = re.sub(r"@admin_required(\s*\n\s*def " + func + r"\()",
                    r"@role_required('moderator')\1", s, count=1)
        if s2 != s:
            s, changed = s2, True
    if "elif user.is_admin:" in s and "user.role_level >= current_user.role_level" not in s:
        s = re.sub(r"elif user\.is_admin:\s*\n(\s*)flash\([^\n]*Nu po[^\n]*administrator[^\n]*\)",
                   "elif user.role_level >= current_user.role_level:\n\\1flash('Nu poti bana un utilizator cu rol egal sau superior!', 'danger')",
                   s, count=1)
        changed = True
    return s, ('ok' if changed else 'skip')


# --------------------------------------------------------------- users.html
ROLE_CELL_NEW = '''<td>
            {% if u.role_level >= 3 %}<span class="admin-badge warning"><i class="fa-solid fa-shield"></i> Admin</span>
            {% elif u.role_level == 2 %}<span class="admin-badge info"><i class="fa-solid fa-gavel"></i> Moderator</span>
            {% elif u.role_level == 1 %}<span class="admin-badge info"><i class="fa-solid fa-trophy"></i> Creator</span>
            {% else %}<span class="admin-badge info">User</span>{% endif %}
          </td>'''

ROLE_ACTIONS_NEW = '''{% if u.id != current_user.id %}
              {% if current_user.is_admin %}
              <form method="POST" action="{{ url_for('admin.set_user_role', uid=u.id) }}" style="margin:0; display:flex; align-items:center; gap:4px;">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                <select name="role" onchange="this.form.submit()" class="btn-ghost-premium" style="padding:6px 8px; font-size:11px; border-radius:8px; background:rgba(0,0,0,0.5); color:white; border-color:rgba(167,139,250,0.3);" title="Schimba rolul">
                  <option value="user" {% if u.role_level == 0 %}selected{% endif %}>User</option>
                  <option value="creator" {% if u.role_level == 1 %}selected{% endif %}>Creator</option>
                  <option value="moderator" {% if u.role_level == 2 %}selected{% endif %}>Moderator</option>
                  <option value="admin" {% if u.role_level >= 3 %}selected{% endif %}>Admin</option>
                </select>
              </form>
              {% endif %}
              {% if u.role_level < current_user.role_level %}
              <form method="POST" action="{{ url_for('admin.toggle_ban', uid=u.id) }}" style="margin: 0;">
                <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
                <button class="btn-ghost-premium" style="padding: 6px 12px; font-size: 11px; border-radius: 8px; color: {% if u.is_banned %}#34d399{% else %}#f87171{% endif %}; border-color: {% if u.is_banned %}rgba(16, 185, 129, 0.3){% else %}rgba(239, 68, 68, 0.3){% endif %};" title="{% if u.is_banned %}Debaneaza{% else %}Baneaza{% endif %}">
                  {% if u.is_banned %}<i class="fa-solid fa-unlock"></i> Unban{% else %}<i class="fa-solid fa-ban"></i> Ban{% endif %}
                </button>
              </form>
              {% endif %}
            {% endif %}'''


def patch_users_html(s):
    if 'admin.set_user_role' in s:
        return s, 'skip'
    changed = False
    # role badge cell
    s2 = re.sub(r'<td>\s*\n\s*{% if u\.is_admin %}\s*\n\s*<span class="admin-badge warning">.*?Admin</span>\s*\n\s*{% else %}\s*\n\s*<span class="admin-badge info">User</span>\s*\n\s*{% endif %}\s*\n\s*</td>',
                ROLE_CELL_NEW, s, count=1, flags=re.S)
    if s2 != s:
        s, changed = s2, True
    # actions: promote/demote + ban -> role dropdown + ban
    s2 = re.sub(r"{% if u\.id != current_user\.id %}\s*\n\s*<form method=\"POST\" action=\"{{ url_for\('admin\.toggle_admin'.*?{% endif %}\s*\n\s*{% endif %}",
                ROLE_ACTIONS_NEW, s, count=1, flags=re.S)
    if s2 != s:
        s, changed = s2, True
    # gate GP + password to admins
    if 'admin.manage_gp' in s and "{% if current_user.is_admin %}\n            <form method=\"POST\" action=\"{{ url_for('admin.manage_gp'" not in s:
        s2 = re.sub(r"(<form method=\"POST\" action=\"{{ url_for\('admin\.manage_gp'.*?<form method=\"POST\" action=\"{{ url_for\('admin\.change_password'.*?</form>)",
                    r"{% if current_user.is_admin %}\n            \1\n            {% endif %}", s, count=1, flags=re.S)
        if s2 != s:
            s, changed = s2, True
    return s, ('ok' if changed else 'skip')


def patch_layout(s):
    # Ascunde de moderatori elementele admin-only din nav-ul /admin.
    if "{% if current_user.is_admin %}<a href=\"{{ url_for('admin.dashboard')" in s:
        return s, 'skip'
    targets = [('dashboard', 'Overview'), ('list_tournaments', 'Turnee'),
               ('list_pages', 'Pagini Simple'), ('edit_sponsors', 'Sponsori'),
               ('edit_game_banners', 'Banere Jocuri')]
    changed = False
    for ep, label in targets:
        pat = (r"(<a href=\"{{ url_for\('admin\." + ep +
               r"'\)[^>]*>\s*\n\s*<i[^<]*</i>\s*" + re.escape(label) + r"\s*\n\s*</a>)")
        s2 = re.sub(pat, r"{% if current_user.is_admin %}\1{% endif %}", s, count=1)
        if s2 != s:
            s, changed = s2, True
    return s, ('ok' if changed else 'skip')


def patch_base(s):
    # Linkul de panou din navbar-ul principal devine vizibil moderatorilor.
    if "url_for('admin.dashboard') if current_user.is_admin else" in s:
        return s, 'skip'
    changed = False
    desktop_new = ("{% if current_user.is_moderator %}\n"
                   "            <a href=\"{{ url_for('admin.dashboard') if current_user.is_admin else url_for('admin.list_users') }}\" class=\"nav-link-pill hide-on-mobile\" title=\"{{ 'Admin' if current_user.is_admin else 'Moderare' }}\" style=\"color: #fbbf24; background: rgba(245, 166, 35, 0.1); margin-right: 10px; width: 36px; height: 36px; padding: 0; display: flex; justify-content: center; align-items: center; border-radius: 50%;\"><i class=\"fa-solid fa-shield\"></i></a>\n"
                   "          {% endif %}")
    s2 = re.sub(r"{% if current_user\.is_admin %}\s*\n\s*<a href=\"{{ url_for\('admin\.dashboard'\) }}\" class=\"nav-link-pill hide-on-mobile\".*?</a>\s*\n\s*{% endif %}",
                lambda m: desktop_new, s, count=1, flags=re.S)
    if s2 != s:
        s, changed = s2, True
    mobile_new = ("{% if current_user.is_moderator %}\n"
                  "        <a href=\"{{ url_for('admin.dashboard') if current_user.is_admin else url_for('admin.list_users') }}\" class=\"drawer-link\" onclick=\"closeMobileDrawer()\" style=\"color: #fbbf24;\"><i class=\"fa-solid fa-shield\" style=\"color: #fbbf24;\"></i> {{ 'Panou Admin' if current_user.is_admin else 'Moderare' }}</a>\n"
                  "      {% endif %}")
    s2 = re.sub(r"{% if current_user\.is_admin %}\s*\n\s*<a href=\"{{ url_for\('admin\.dashboard'\) }}\" class=\"drawer-link\".*?Panou Admin</a>\s*\n\s*{% endif %}",
                lambda m: mobile_new, s, count=1, flags=re.S)
    if s2 != s:
        s, changed = s2, True
    return s, ('ok' if changed else 'skip')


def main():
    edit('app/models.py', patch_models)
    write_new('app/permissions.py', PERMISSIONS_PY)
    write_new('scripts/add_user_role.py', ADD_USER_ROLE_PY)
    edit('app/tournaments/routes.py', patch_tournaments)
    edit('app/admin/routes.py', patch_admin)
    edit('app/templates/admin/users.html', patch_users_html)
    edit('app/templates/admin/layout.html', patch_layout)
    edit('app/templates/base.html', patch_base)

    print("\n=== REZULTAT ===")
    for x in OK:
        print("  [OK]   ", x)
    for x in SKIP:
        print("  [SKIP] ", x, "(deja aplicat sau anchor negasit)")
    for x in FAIL:
        print("  [FAIL] ", x)
    print("\nUrmatorul pas: python scripts/add_user_role.py   (apoi restart aplicatie)")


# new-file contents are appended below by the build step
PERMISSIONS_PY = r'''"""Permisiuni centralizate pentru sistemul de roluri.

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
'''
ADD_USER_ROLE_PY = r'''"""Adauga coloana `role` pe tabela users si o populeaza din is_admin.

Idempotent: poate fi rulat de mai multe ori fara efecte secundare.
Functioneaza atat pe MySQL (productie), cat si pe SQLite (dev), pentru ca
foloseste engine-ul aplicatiei prin SQLAlchemy.

Rulare:
    python scripts/add_user_role.py
"""
from app import create_app, db
from sqlalchemy import text

app = create_app()

with app.app_context():
    # 1) Adauga coloana (daca nu exista deja)
    try:
        db.session.execute(text(
            "ALTER TABLE users ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'user'"))
        db.session.commit()
        print("[OK] Coloana 'role' a fost adaugata.")
    except Exception as e:
        db.session.rollback()
        print("[SKIP] Coloana 'role' exista probabil deja:", str(e)[:120])

    # 2) Backfill: adminii existenti devin role='admin'
    try:
        res = db.session.execute(text(
            "UPDATE users SET role='admin' "
            "WHERE is_admin = 1 AND (role IS NULL OR role = 'user')"))
        db.session.commit()
        print(f"[OK] Backfill admin -> role='admin' ({res.rowcount} randuri).")
    except Exception as e:
        db.session.rollback()
        print("[ERR] Backfill esuat:", str(e)[:120])

    print("Gata.")
'''


if __name__ == '__main__':
    main()
