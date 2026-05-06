import services.sheet_db as db
from datetime import datetime

class TransactionDto:
    def __init__(self, d):
        self.id = int(d.get('id', 0)) if d.get('id') else 0
        self.portfolio_item_id = int(d.get('portfolio_item_id', 0)) if d.get('portfolio_item_id') else 0
        self.type = d.get('type', '')
        self.date = datetime.strptime(d.get('date'), '%Y-%m-%d').date() if d.get('date') else None
        self.shares = int(d.get('shares', 0)) if d.get('shares') else 0
        self.currency = d.get('currency', '')
        self.price_per_share = float(d.get('price_per_share', 0)) if d.get('price_per_share') else 0.0
        self.exchange_rate = float(d.get('exchange_rate', 0)) if d.get('exchange_rate') else 0.0
        self.total_amount = float(d.get('total_amount', 0)) if d.get('total_amount') else 0.0
        self.memo = d.get('memo', '')

class DividendDto:
    def __init__(self, d):
        self.id = int(d.get('id', 0)) if d.get('id') else 0
        self.portfolio_item_id = int(d.get('portfolio_item_id', 0)) if d.get('portfolio_item_id') else 0
        self.date = datetime.strptime(d.get('date'), '%Y-%m-%d').date() if d.get('date') else None
        self.currency = d.get('currency', '')
        self.amount = float(d.get('amount', 0)) if d.get('amount') else 0.0
        self.exchange_rate = float(d.get('exchange_rate', 0)) if d.get('exchange_rate') else 0.0

def add_transaction(item_id, type, date_str, shares, currency, price_per_share, exchange_rate, memo):
    total_amount = float(shares) * float(price_per_share)
    data = {
        'portfolio_item_id': item_id,
        'type': type.upper(),
        'date': date_str,
        'shares': shares,
        'currency': currency,
        'price_per_share': price_per_share,
        'exchange_rate': exchange_rate,
        'total_amount': total_amount,
        'memo': memo
    }
    new_data = db.insert('Transactions', data)
    return TransactionDto(new_data)

def add_dividend(item_id, date_str, currency, amount, exchange_rate):
    data = {
        'portfolio_item_id': item_id,
        'date': date_str,
        'currency': currency,
        'amount': amount,
        'exchange_rate': exchange_rate
    }
    new_data = db.insert('Dividends', data)
    return DividendDto(new_data)

def get_transactions(item_id):
    all_tx = db.get_all('Transactions')
    filtered = [TransactionDto(tx) for tx in all_tx if str(tx.get('portfolio_item_id')) == str(item_id)]
    filtered.sort(key=lambda x: x.date, reverse=True)
    return filtered

def get_dividends(item_id):
    all_div = db.get_all('Dividends')
    filtered = [DividendDto(d) for d in all_div if str(d.get('portfolio_item_id')) == str(item_id)]
    return filtered

