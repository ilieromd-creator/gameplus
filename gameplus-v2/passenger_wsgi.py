import os
import sys

# Adaugă folderul curent în path
sys.path.insert(0, os.path.dirname(__file__))

# Phusion Passenger (cPanel) caută o variabilă numită 'application'
from run import app as application
