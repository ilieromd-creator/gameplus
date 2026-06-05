from flask import Blueprint

scrims = Blueprint('scrims', __name__)

from app.scrims import routes
