from flask import Flask, render_template, request, jsonify
from config import Config
from models import db
import services.portfolio_service as ps
import services.transaction_service as ts
import services.dashboard_service as ds
import services.price_service as prs

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        
    @app.route('/')
    def index():
        return render_template('index.html')

    # --- API Routes ---
    
    @app.route('/api/portfolios', methods=['GET'])
    def get_portfolios():
        portfolios = ps.get_all_portfolios()
        return jsonify([{'id': p.id, 'name': p.name, 'rebalance_cycle': p.rebalance_cycle, 'last_rebalanced': p.last_rebalanced.strftime('%Y-%m-%d') if p.last_rebalanced else None} for p in portfolios])

    @app.route('/api/portfolios', methods=['POST'])
    def create_portfolio():
        data = request.json
        p = ps.create_portfolio(data['name'], data.get('rebalance_cycle', '6month'))
        return jsonify({'id': p.id, 'name': p.name}), 201

    @app.route('/api/portfolios/<int:p_id>', methods=['DELETE'])
    def delete_portfolio(p_id):
        success = ps.delete_portfolio(p_id)
        return jsonify({'success': success})
        
    @app.route('/api/portfolios/<int:p_id>/items', methods=['POST'])
    def add_item(p_id):
        data = request.json
        item = ps.add_portfolio_item(p_id, data['name'], data['ticker'], data['exchange'], float(data['target_ratio']))
        return jsonify({'id': item.id}), 201

    @app.route('/api/items/<int:item_id>', methods=['DELETE'])
    def delete_item(item_id):
        success = ps.delete_portfolio_item(item_id)
        return jsonify({'success': success})

    @app.route('/api/items/<int:item_id>', methods=['PUT'])
    def update_item(item_id):
        data = request.json
        success = ps.update_portfolio_item(item_id, float(data['target_ratio']))
        return jsonify({'success': success})

    @app.route('/api/transactions', methods=['POST'])
    def add_transaction():
        data = request.json
        t = ts.add_transaction(
            data['item_id'], data['type'], data['date'], int(data['shares']), 
            data['currency'], float(data['price_per_share']), float(data['exchange_rate']), data.get('memo')
        )
        return jsonify({'id': t.id}), 201

    @app.route('/api/dividends', methods=['POST'])
    def add_dividend():
        data = request.json
        d = ts.add_dividend(
            data['item_id'], data['date'], data['currency'], 
            float(data['amount']), float(data['exchange_rate'])
        )
        return jsonify({'id': d.id}), 201

    @app.route('/api/dashboard/<int:p_id>', methods=['GET'])
    def get_dashboard(p_id):
        data = ds.get_portfolio_dashboard(p_id)
        if not data:
            return jsonify({'error': 'Not found'}), 404
        return jsonify(data)
        
    @app.route('/api/price/current', methods=['GET'])
    def get_current_price():
        ticker = request.args.get('ticker')
        if not ticker:
            return jsonify({'exchange_rate': prs.get_exchange_rate()})
        price = prs.get_current_price(ticker)
        rate = prs.get_exchange_rate()
        return jsonify({'price': price, 'exchange_rate': rate})

    @app.route('/api/purchase/analyze', methods=['POST'])
    def analyze_purchase():
        data = request.json
        p_id = data.get('portfolio_id')
        total_amount = float(data.get('total_amount', 0)) 
        
        dashboard = ds.get_portfolio_dashboard(p_id)
        if not dashboard:
            return jsonify({'error': 'Not found'}), 404
            
        rate = dashboard['current_exchange_rate']
        
        results = []
        for item in dashboard['items']:
            target_amount_krw = total_amount * (item['target_ratio'] / 100.0)
            
            if item['exchange'] == 'KRX':
                price_krw = item['current_price']
                recommended_shares = int(target_amount_krw / price_krw) if price_krw > 0 else 0
            else:
                target_amount_usd = target_amount_krw / rate
                price_usd = item['current_price']
                recommended_shares = int(target_amount_usd / price_usd) if price_usd > 0 else 0
                
            results.append({
                'item_id': item['id'],
                'name': item['name'],
                'ticker': item['ticker'],
                'target_amount_krw': target_amount_krw,
                'recommended_shares': recommended_shares,
                'current_price': item['current_price'],
                'exchange': item['exchange']
            })
            
        return jsonify(results)

    @app.route('/api/rebalance/analyze/<int:p_id>', methods=['GET'])
    def analyze_rebalance(p_id):
        results = ds.analyze_rebalance(p_id)
        return jsonify(results)

    @app.route('/api/portfolios/<int:p_id>/rebalance', methods=['POST'])
    def record_rebalance(p_id):
        data = request.json
        success = ps.record_rebalance(p_id, data['date'])
        return jsonify({'success': success})

    @app.route('/api/search', methods=['GET'])
    def search_ticker():
        query = request.args.get('q', '')
        if not query:
            return jsonify([])
        results = prs.search_ticker(query)
        return jsonify(results)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5001)
