import services.sheet_db as db
from datetime import datetime

class PortfolioDto:
    def __init__(self, d):
        self.id = int(d.get('id', 0)) if d.get('id') else 0
        self.name = d.get('name', '')
        self.rebalance_cycle = d.get('rebalance_cycle', '')
        lr = d.get('last_rebalanced')
        self.last_rebalanced = datetime.strptime(lr, '%Y-%m-%d') if lr and lr != 'None' else None
        
        # Load items
        all_items = db.get_all('Items')
        self.items = [PortfolioItemDto(i) for i in all_items if str(i.get('portfolio_id')) == str(self.id)]

class PortfolioItemDto:
    def __init__(self, d):
        self.id = int(d.get('id', 0)) if d.get('id') else 0
        self.portfolio_id = int(d.get('portfolio_id', 0)) if d.get('portfolio_id') else 0
        self.name = d.get('name', '')
        self.ticker = d.get('ticker', '')
        self.exchange = d.get('exchange', '')
        self.target_ratio = float(d.get('target_ratio', 0)) if d.get('target_ratio') else 0.0

def get_all_portfolios():
    data = db.get_all('Portfolios')
    return [PortfolioDto(d) for d in data]

def create_portfolio(name, rebalance_cycle):
    data = {'name': name, 'rebalance_cycle': rebalance_cycle, 'last_rebalanced': ''}
    new_data = db.insert('Portfolios', data)
    return PortfolioDto(new_data)

def get_portfolio(portfolio_id):
    data, _ = db.get_by_id('Portfolios', portfolio_id)
    if data:
        return PortfolioDto(data)
    return None

def delete_portfolio(portfolio_id):
    # cascade delete
    p = get_portfolio(portfolio_id)
    if p:
        for item in p.items:
            delete_portfolio_item(item.id)
        return db.delete('Portfolios', portfolio_id)
    return False

def add_portfolio_item(portfolio_id, name, ticker, exchange, target_ratio):
    data = {
        'portfolio_id': portfolio_id,
        'name': name,
        'ticker': ticker,
        'exchange': exchange,
        'target_ratio': target_ratio
    }
    new_data = db.insert('Items', data)
    return PortfolioItemDto(new_data)

def delete_portfolio_item(item_id):
    # delete related transactions and dividends
    all_tx = db.get_all('Transactions')
    for tx in all_tx:
        if str(tx.get('portfolio_item_id')) == str(item_id):
            db.delete('Transactions', tx.get('id'))
            
    all_div = db.get_all('Dividends')
    for div in all_div:
        if str(div.get('portfolio_item_id')) == str(item_id):
            db.delete('Dividends', div.get('id'))
            
    return db.delete('Items', item_id)

def update_portfolio_item(item_id, target_ratio):
    data, _ = db.get_by_id('Items', item_id)
    if data:
        data['target_ratio'] = target_ratio
        return db.update('Items', item_id, data)
    return False

def record_rebalance(portfolio_id, date_str):
    data, _ = db.get_by_id('Portfolios', portfolio_id)
    if data:
        data['last_rebalanced'] = date_str
        return db.update('Portfolios', portfolio_id, data)
    return False
