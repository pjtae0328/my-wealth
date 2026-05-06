from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Portfolio(db.Model):
    __tablename__ = 'portfolios'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    rebalance_cycle = db.Column(db.String(20), default='6month') # '6month' or '1year'
    last_rebalanced = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('PortfolioItem', backref='portfolio', cascade="all, delete-orphan", lazy=True)

class PortfolioItem(db.Model):
    __tablename__ = 'portfolio_items'
    
    id = db.Column(db.Integer, primary_key=True)
    portfolio_id = db.Column(db.Integer, db.ForeignKey('portfolios.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    ticker = db.Column(db.String(50), nullable=False)
    exchange = db.Column(db.String(20), nullable=False) # 'KRX', 'NYSE', 'NASDAQ'
    target_ratio = db.Column(db.Float, nullable=False) # %
    
    transactions = db.relationship('Transaction', backref='portfolio_item', cascade="all, delete-orphan", lazy=True)
    dividends = db.relationship('Dividend', backref='portfolio_item', cascade="all, delete-orphan", lazy=True)

class Transaction(db.Model):
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    portfolio_item_id = db.Column(db.Integer, db.ForeignKey('portfolio_items.id'), nullable=False)
    type = db.Column(db.String(10), nullable=False) # 'BUY', 'SELL'
    date = db.Column(db.Date, nullable=False)
    shares = db.Column(db.Integer, nullable=False)
    currency = db.Column(db.String(10), nullable=False, default='KRW') # 'KRW', 'USD'
    price_per_share = db.Column(db.Float, nullable=False)
    exchange_rate = db.Column(db.Float, nullable=False, default=1.0)
    total_amount = db.Column(db.Float, nullable=False)
    memo = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Dividend(db.Model):
    __tablename__ = 'dividends'
    
    id = db.Column(db.Integer, primary_key=True)
    portfolio_item_id = db.Column(db.Integer, db.ForeignKey('portfolio_items.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    currency = db.Column(db.String(10), nullable=False, default='KRW') # 'KRW', 'USD'
    amount = db.Column(db.Float, nullable=False)
    exchange_rate = db.Column(db.Float, nullable=False, default=1.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
