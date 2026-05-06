import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

class Config:
    SECRET_KEY = 'super-secret-key-for-portfolio-app'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(DATA_DIR, 'portfolio.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
