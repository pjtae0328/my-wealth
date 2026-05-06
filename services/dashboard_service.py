from models import Portfolio, Transaction, Dividend
from services.price_service import get_current_price, get_exchange_rate

def get_portfolio_dashboard(portfolio_id):
    portfolio = Portfolio.query.get(portfolio_id)
    if not portfolio:
        return None
        
    current_exchange_rate = get_exchange_rate()
    
    items_data = []
    total_invested_krw = 0.0
    total_current_value_krw = 0.0
    total_dividend_krw = 0.0
    
    for item in portfolio.items:
        transactions = Transaction.query.filter_by(portfolio_item_id=item.id).all()
        dividends = Dividend.query.filter_by(portfolio_item_id=item.id).all()
        
        owned_shares = 0
        invested_krw = 0.0
        invested_original = 0.0 
        
        for t in transactions:
            amount_krw = t.total_amount * t.exchange_rate
            if t.type == 'BUY':
                owned_shares += t.shares
                invested_krw += amount_krw
                invested_original += t.total_amount
            elif t.type == 'SELL':
                if owned_shares > 0:
                    avg_cost_krw = invested_krw / owned_shares
                    avg_cost_orig = invested_original / owned_shares
                    owned_shares -= t.shares
                    invested_krw -= (avg_cost_krw * t.shares)
                    invested_original -= (avg_cost_orig * t.shares)
                    # prevent floating point issues
                    invested_krw = max(0, invested_krw)
                    invested_original = max(0, invested_original)
        
        item_dividend_krw = sum(d.amount * d.exchange_rate for d in dividends)
        
        current_price = get_current_price(item.ticker)
        
        if item.exchange == 'KRX':
            current_value_krw = owned_shares * current_price
            current_value_original = current_value_krw
        else:
            current_value_original = owned_shares * current_price
            current_value_krw = current_value_original * current_exchange_rate
            
        total_invested_krw += invested_krw
        total_current_value_krw += current_value_krw
        total_dividend_krw += item_dividend_krw
        
        yield_krw = 0.0
        if invested_krw > 0:
            yield_krw = ((current_value_krw - invested_krw) / invested_krw) * 100
            
        yield_original = 0.0
        if invested_original > 0:
            yield_original = ((current_value_original - invested_original) / invested_original) * 100
            
        avg_cost_krw = (invested_krw / owned_shares) if owned_shares > 0 else 0.0
        avg_cost_original = (invested_original / owned_shares) if owned_shares > 0 else 0.0
            
        items_data.append({
            'id': item.id,
            'name': item.name,
            'ticker': item.ticker,
            'exchange': item.exchange,
            'target_ratio': item.target_ratio,
            'owned_shares': owned_shares,
            'invested_krw': invested_krw,
            'invested_original': invested_original,
            'current_price': current_price,
            'avg_cost_krw': avg_cost_krw,
            'avg_cost_original': avg_cost_original,
            'current_value_krw': current_value_krw,
            'current_value_original': current_value_original,
            'dividend_krw': item_dividend_krw,
            'yield_krw': yield_krw,
            'yield_original': yield_original,
            'currency': 'KRW' if item.exchange == 'KRX' else 'USD'
        })
        
    for item in items_data:
        item['current_ratio'] = (item['current_value_krw'] / total_current_value_krw * 100) if total_current_value_krw > 0 else 0.0
        item['ratio_diff'] = item['current_ratio'] - item['target_ratio']
        
    total_yield_krw = 0.0
    if total_invested_krw > 0:
        total_yield_krw = ((total_current_value_krw - total_invested_krw) / total_invested_krw) * 100
        
    return {
        'portfolio_id': portfolio.id,
        'portfolio_name': portfolio.name,
        'rebalance_cycle': portfolio.rebalance_cycle,
        'last_rebalanced': portfolio.last_rebalanced.strftime('%Y-%m-%d') if portfolio.last_rebalanced else None,
        'current_exchange_rate': current_exchange_rate,
        'total_invested_krw': total_invested_krw,
        'total_current_value_krw': total_current_value_krw,
        'total_dividend_krw': total_dividend_krw,
        'total_profit_krw': total_current_value_krw - total_invested_krw,
        'total_yield_krw': total_yield_krw,
        'items': items_data
    }

def analyze_rebalance(portfolio_id):
    dashboard = get_portfolio_dashboard(portfolio_id)
    if not dashboard:
        return []
        
    items = dashboard['items']
    total_value = dashboard['total_current_value_krw']
    exchange_rate = dashboard['current_exchange_rate']

    results = []
    buy_items = []
    sell_items = []
    
    for item in items:
        target_value_krw = total_value * (item['target_ratio'] / 100.0)
        diff_krw = target_value_krw - item['current_value_krw']
        
        # Determine price per share in KRW
        if item['exchange'] == 'KRX':
            price_krw = item['current_price']
        else:
            price_krw = item['current_price'] * exchange_rate
            
        if price_krw > 0:
            diff_shares = diff_krw / price_krw
        else:
            diff_shares = 0
            
        action = 'HOLD'
        if diff_shares >= 1:
            action = 'BUY'
        elif diff_shares <= -1:
            action = 'SELL'
            
        recommended_shares = int(abs(diff_shares))
        
        if recommended_shares > 0:
            result_obj = {
                'item_id': item['id'],
                'name': item['name'],
                'ticker': item['ticker'],
                'action': action,
                'recommended_shares': recommended_shares,
                'diff_krw': diff_krw,
                'target_value_krw': target_value_krw,
                'price_krw': price_krw,
                'current_price': item['current_price'],
                'exchange': item['exchange']
            }
            results.append(result_obj)
            if action == 'BUY':
                buy_items.append(result_obj)
            elif action == 'SELL':
                sell_items.append(result_obj)

    # Post-process: If the total cash from all sells cannot afford even 1 share of the cheapest BUY item
    # (or if there are no BUY items), do not recommend selling.
    if sell_items:
        total_sell_cash = sum(s['recommended_shares'] * s['price_krw'] for s in sell_items)
        min_buy_price = min((b['price_krw'] for b in buy_items), default=float('inf'))
        
        if total_sell_cash < min_buy_price:
            for s in sell_items:
                s['action'] = 'HOLD'
                s['recommended_shares'] = 0
                
    # Filter out the canceled sells
    final_results = [r for r in results if r['recommended_shares'] > 0]
            
    return final_results
