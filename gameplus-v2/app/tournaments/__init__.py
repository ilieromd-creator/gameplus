from flask import Blueprint
tournaments = Blueprint('tournaments', __name__)
from app.tournaments import routes
