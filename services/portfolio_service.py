from models import db, Portfolio, PortfolioItem

def get_all_portfolios():
    return Portfolio.query.all()

def create_portfolio(name, rebalance_cycle):
    p = Portfolio(name=name, rebalance_cycle=rebalance_cycle)
    db.session.add(p)
    db.session.commit()
    return p

def get_portfolio(portfolio_id):
    return Portfolio.query.get(portfolio_id)

def delete_portfolio(portfolio_id):
    p = Portfolio.query.get(portfolio_id)
    if p:
        db.session.delete(p)
        db.session.commit()
        return True
    return False

def add_portfolio_item(portfolio_id, name, ticker, exchange, target_ratio):
    item = PortfolioItem(
        portfolio_id=portfolio_id,
        name=name,
        ticker=ticker,
        exchange=exchange,
        target_ratio=target_ratio
    )
    db.session.add(item)
    db.session.commit()
    return item

def delete_portfolio_item(item_id):
    item = PortfolioItem.query.get(item_id)
    if item:
        db.session.delete(item)
        db.session.commit()
        return True
    return False

def update_portfolio_item(item_id, target_ratio):
    item = PortfolioItem.query.get(item_id)
    if item:
        item.target_ratio = target_ratio
        db.session.commit()
        return True
    return False

from datetime import datetime

def record_rebalance(portfolio_id, date_str):
    p = Portfolio.query.get(portfolio_id)
    if p:
        try:
            p.last_rebalanced = datetime.strptime(date_str, '%Y-%m-%d')
            db.session.commit()
            return True
        except ValueError:
            pass
    return False
