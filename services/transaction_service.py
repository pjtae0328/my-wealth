from models import db, Transaction, Dividend
from datetime import datetime

def add_transaction(item_id, type, date_str, shares, currency, price_per_share, exchange_rate, memo):
    date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
    total_amount = shares * price_per_share
    
    t = Transaction(
        portfolio_item_id=item_id,
        type=type.upper(),
        date=date_obj,
        shares=shares,
        currency=currency,
        price_per_share=price_per_share,
        exchange_rate=exchange_rate,
        total_amount=total_amount,
        memo=memo
    )
    db.session.add(t)
    db.session.commit()
    return t

def add_dividend(item_id, date_str, currency, amount, exchange_rate):
    date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
    
    d = Dividend(
        portfolio_item_id=item_id,
        date=date_obj,
        currency=currency,
        amount=amount,
        exchange_rate=exchange_rate
    )
    db.session.add(d)
    db.session.commit()
    return d

def get_transactions(item_id):
    return Transaction.query.filter_by(portfolio_item_id=item_id).order_by(Transaction.date.desc()).all()
