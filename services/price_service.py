import yfinance as yf

def get_current_price(ticker):
    try:
        stock = yf.Ticker(ticker)
        # Use history to get the last close
        hist = stock.history(period="1d")
        if not hist.empty:
            return hist['Close'].iloc[-1]
        
        # fallback to info if history is empty
        info = stock.info
        if 'currentPrice' in info:
            return info['currentPrice']
        elif 'regularMarketPrice' in info:
            return info['regularMarketPrice']
        return 0.0
    except Exception as e:
        print(f"Error fetching price for {ticker}: {e}")
        return 0.0

import requests

def get_exchange_rate():
    try:
        # yfinance KRW=X returns 429 Too Many Requests recently,
        # using a reliable free open exchange rate API instead.
        response = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5)
        data = response.json()
        if 'rates' in data and 'KRW' in data['rates']:
            return float(data['rates']['KRW'])
        return 1300.0
    except Exception as e:
        print(f"Error fetching exchange rate: {e}")
        return 1300.0

def search_ticker(query):
    try:
        url = f"https://query2.finance.yahoo.com/v1/finance/search?q={query}&quotesCount=10&newsCount=0"
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=5)
        data = response.json()
        results = []
        if 'quotes' in data:
            for q in data['quotes']:
                if 'symbol' in q and 'shortname' in q:
                    results.append({
                        'symbol': q['symbol'],
                        'name': q['shortname'],
                        'exchange': q.get('exchange', ''),
                        'type': q.get('quoteType', '')
                    })
        return results
    except Exception as e:
        print(f"Error searching ticker: {e}")
        return []
