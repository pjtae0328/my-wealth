// Global State
let currentPortfolioId = null;
let portfolios = [];
let dashboardData = null;
let globalExchangeRate = 1300;
let portfolioChartInstance = null;

// Global Loading Indicator Wrapper
const originalFetch = window.fetch;
let activeRequests = 0;
window.fetch = async function(...args) {
    activeRequests++;
    document.getElementById('global-loading').style.display = 'flex';
    try {
        return await originalFetch(...args);
    } finally {
        activeRequests--;
        if (activeRequests <= 0) {
            activeRequests = 0;
            document.getElementById('global-loading').style.display = 'none';
        }
    }
};

// Initialization
document.addEventListener('DOMContentLoaded', () => {
    lucide.createIcons();
    initRouting();
    fetchExchangeRate();
    loadPortfolios();
    
    // Form listeners
    document.getElementById('form-portfolio').addEventListener('submit', handleCreatePortfolio);
    document.getElementById('form-item').addEventListener('submit', handleAddItem);
    document.getElementById('form-transaction').addEventListener('submit', handleAddTransaction);
    document.getElementById('form-dividend').addEventListener('submit', handleAddDividend);
    
    // Set default dates
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('tx-date').value = today;
    document.getElementById('div-date').value = today;
});

function initRouting() {
    document.querySelectorAll('.nav-item').forEach(nav => {
        nav.addEventListener('click', (e) => {
            e.preventDefault();
            const view = e.currentTarget.getAttribute('data-view');
            
            // update active classes
            document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
            if(view === 'home' || view === 'portfolios') {
                document.querySelector('.nav-item[data-view="home"]').classList.add('active');
                showView('home');
                loadPortfolios();
            }
        });
    });
}

function showView(viewName) {
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    
    if (viewName === 'home') {
        document.getElementById('view-home').classList.add('active');
        document.getElementById('page-title').textContent = '내 포트폴리오';
        document.getElementById('btn-new-portfolio').style.display = 'inline-flex';
    } else if (viewName === 'portfolio-detail') {
        document.getElementById('view-portfolio-detail').classList.add('active');
        document.getElementById('btn-new-portfolio').style.display = 'none';
    }
}

async function fetchExchangeRate() {
    try {
        const res = await fetch('/api/price/current');
        const data = await res.json();
        globalExchangeRate = data.exchange_rate;
        document.getElementById('global-exchange-rate').textContent = `₩ ${globalExchangeRate.toLocaleString('ko-KR', {maximumFractionDigits:2})}`;
        document.getElementById('tx-rate').value = globalExchangeRate.toFixed(2);
        document.getElementById('div-rate').value = globalExchangeRate.toFixed(2);
    } catch(e) { console.error("Exchange rate fetch failed"); }
}

async function loadPortfolios() {
    try {
        const res = await fetch('/api/portfolios');
        portfolios = await res.json();
        renderPortfolios();
    } catch(e) { console.error(e); }
}

function renderPortfolios() {
    const list = document.getElementById('portfolio-list');
    list.innerHTML = '';
    
    portfolios.forEach(p => {
        const card = document.createElement('div');
        card.className = 'portfolio-card glass';
        
        let isRebalanceNeeded = false;
        if(p.last_rebalanced) {
            const lastDate = new Date(p.last_rebalanced);
            const now = new Date();
            const diffMonths = (now.getFullYear() - lastDate.getFullYear()) * 12 + (now.getMonth() - lastDate.getMonth());
            if(p.rebalance_cycle === '6month' && diffMonths >= 6) isRebalanceNeeded = true;
            if(p.rebalance_cycle === '1year' && diffMonths >= 12) isRebalanceNeeded = true;
        } else {
            isRebalanceNeeded = true; 
        }
        
        let badgeHTML = isRebalanceNeeded ? '<div class="rebalance-badge">리밸런싱 필요</div>' : '';
        
        card.innerHTML = `
            ${badgeHTML}
            <h3>${p.name}</h3>
            <p>리밸런싱 주기: ${p.rebalance_cycle === '6month' ? '6개월' : '1년'}</p>
            <p>마지막 리밸런싱: ${p.last_rebalanced || '없음'}</p>
        `;
        card.onclick = () => loadPortfolioDetail(p.id);
        list.appendChild(card);
    });
}

document.getElementById('btn-new-portfolio').onclick = () => openModal('modal-portfolio');

async function handleCreatePortfolio(e) {
    e.preventDefault();
    const name = document.getElementById('port-name').value;
    const cycle = document.getElementById('port-cycle').value;
    
    try {
        await fetch('/api/portfolios', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({name, rebalance_cycle: cycle})
        });
        closeModal('modal-portfolio');
        loadPortfolios();
    } catch(e) { console.error(e); }
}

async function loadPortfolioDetail(id) {
    currentPortfolioId = id;
    try {
        const res = await fetch(`/api/dashboard/${id}`);
        dashboardData = await res.json();
        
        document.getElementById('page-title').textContent = dashboardData.portfolio_name;
        
        // Update top cards
        document.getElementById('det-invested').textContent = `₩ ${dashboardData.total_invested_krw.toLocaleString('ko-KR', {maximumFractionDigits:0})}`;
        document.getElementById('det-value').textContent = `₩ ${dashboardData.total_current_value_krw.toLocaleString('ko-KR', {maximumFractionDigits:0})}`;
        
        const profitEl = document.getElementById('det-profit');
        const profitText = `₩ ${dashboardData.total_profit_krw.toLocaleString('ko-KR', {maximumFractionDigits:0})} (${dashboardData.total_yield_krw.toFixed(2)}%)`;
        profitEl.textContent = profitText;
        profitEl.className = dashboardData.total_yield_krw >= 0 ? 'profit-up' : 'profit-down';
        
        document.getElementById('det-dividend').textContent = `₩ ${dashboardData.total_dividend_krw.toLocaleString('ko-KR', {maximumFractionDigits:0})}`;
        
        renderItemsTable(dashboardData.items);
        renderChart(dashboardData.items);
        
        // Populate dropdowns for modals
        populateItemDropdowns();
        
        showView('portfolio-detail');
    } catch(e) { console.error(e); }
}

function renderItemsTable(items) {
    const tbody = document.getElementById('det-items-tbody');
    tbody.innerHTML = '';
    
    items.forEach(item => {
        let priceStr = '';
        let yieldStr = '';
        let avgCostStr = '';
        
        if (item.exchange === 'KRX') {
            priceStr = `₩ ${item.current_price.toLocaleString('ko-KR', {maximumFractionDigits:0})}`;
            avgCostStr = `₩ ${item.avg_cost_krw.toLocaleString('ko-KR', {maximumFractionDigits:0})}`;
            const yieldClass = item.yield_krw >= 0 ? 'profit-up' : 'profit-down';
            yieldStr = `<span class="${yieldClass}">${item.yield_krw.toFixed(2)}%</span>`;
        } else {
            priceStr = `$ ${item.current_price.toLocaleString('en-US', {maximumFractionDigits:2})} <br><span style="font-size:0.8rem; color:var(--text-secondary)">(₩ ${(item.current_price * dashboardData.current_exchange_rate).toLocaleString('ko-KR', {maximumFractionDigits:0})})</span>`;
            avgCostStr = `$ ${item.avg_cost_original.toLocaleString('en-US', {maximumFractionDigits:2})} <br><span style="font-size:0.8rem; color:var(--text-secondary)">(₩ ${item.avg_cost_krw.toLocaleString('ko-KR', {maximumFractionDigits:0})})</span>`;
            
            const yieldUsdClass = item.yield_original >= 0 ? 'profit-up' : 'profit-down';
            const yieldKrwClass = item.yield_krw >= 0 ? 'profit-up' : 'profit-down';
            yieldStr = `<span class="${yieldKrwClass}">${item.yield_krw.toFixed(2)}% (원화)</span> <br><span style="font-size:0.8rem; color:var(--text-secondary)">($ <span class="${yieldUsdClass}">${item.yield_original.toFixed(2)}%</span>)</span>`;
        }
        
        let ratioStatus = '';
        const diff = item.current_ratio - item.target_ratio;
        if (diff > 0.5) {
            ratioStatus = `<span style="color: #ef476f; font-size: 0.8rem; font-weight: bold;"><br>🔺 초과 (+${diff.toFixed(1)}%)</span>`;
        } else if (diff < -0.5) {
            ratioStatus = `<span style="color: #4ea8de; font-size: 0.8rem; font-weight: bold;"><br>🔻 부족 (${Math.abs(diff).toFixed(1)}%)</span>`;
        } else {
            ratioStatus = `<span style="color: #06d6a0; font-size: 0.8rem; font-weight: bold;"><br>✅ 적정</span>`;
        }

        const profitKrw = item.current_value_krw - item.invested_krw;
        let profitKrwStr = '';
        if (item.invested_krw > 0) {
            const pClass = profitKrw >= 0 ? 'profit-up' : 'profit-down';
            const pSign = profitKrw >= 0 ? '▲ +' : '▼ -';
            profitKrwStr = `<br><span class="${pClass}" style="font-size: 0.8rem; font-weight: bold;">${pSign}₩ ${Math.abs(profitKrw).toLocaleString('ko-KR', {maximumFractionDigits:0})}</span>`;
        }

        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td><strong>${item.name}</strong><br><span style="font-size:0.8rem;color:var(--text-secondary)">${item.ticker}</span></td>
            <td>${item.owned_shares}</td>
            <td>${avgCostStr}</td>
            <td>${priceStr}</td>
            <td>₩ ${item.current_value_krw.toLocaleString('ko-KR', {maximumFractionDigits:0})} ${profitKrwStr}</td>
            <td>₩ ${item.dividend_krw.toLocaleString('ko-KR', {maximumFractionDigits:0})}</td>
            <td>${yieldStr}</td>
            <td>${item.current_ratio.toFixed(1)}% ${ratioStatus}</td>
            <td>${item.target_ratio}%</td>
            <td>
                <button class="btn btn-secondary" style="padding: 4px 8px; font-size: 0.8rem;" onclick="openEditItemModal(${item.id}, '${item.name.replace(/'/g, "\\'")}', ${item.target_ratio})">수정</button>
                <button class="btn btn-danger" style="padding: 4px 8px; font-size: 0.8rem;" onclick="deleteItem(${item.id})">삭제</button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function renderChart(items) {
    const ctx = document.getElementById('portfolioChart').getContext('2d');
    
    if(portfolioChartInstance) portfolioChartInstance.destroy();
    
    const labels = items.map(i => i.name);
    const data = items.map(i => i.current_value_krw);
    
    if(data.every(v => v === 0)) {
        data.fill(0);
        data[0] = 1; 
        labels[0] = '비어있음';
    }
    
    portfolioChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: ['#667eea', '#764ba2', '#00d4aa', '#ff6b6b', '#fca311', '#4ea8de', '#ef476f', '#06d6a0'],
                borderWidth: 0,
                hoverOffset: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'right', labels: { color: '#f8f9fa' } }
            }
        }
    });
}

// Modals
function openModal(id) { 
    document.getElementById(id).classList.add('active'); 
}
function closeModal(id) { 
    document.getElementById(id).classList.remove('active'); 
}

function openAddItemModal() { openModal('modal-item'); }

async function executeStockSearch() {
    const query = document.getElementById('item-search').value.trim();
    const resultsContainer = document.getElementById('search-results');
    
    if (query.length < 2) {
        resultsContainer.style.display = 'none';
        return;
    }
    
    resultsContainer.innerHTML = '<div style="padding:8px;text-align:center;">검색 중...</div>';
    resultsContainer.style.display = 'block';
    
    try {
        const res = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
        const data = await res.json();
        
        if (data.length === 0) {
            resultsContainer.innerHTML = '<div style="padding:8px;text-align:center;">검색 결과가 없습니다.</div>';
            return;
        }
        
        resultsContainer.innerHTML = '';
        data.forEach(item => {
            const div = document.createElement('div');
            div.className = 'search-item';
            div.innerHTML = `<strong>${item.name}</strong> <span style="font-size:0.8rem; color:#a0aec0;">(${item.symbol} / ${item.exchange})</span>`;
            div.onclick = () => {
                document.getElementById('item-name').value = item.name;
                document.getElementById('item-ticker').value = item.symbol;
                
                const exSelect = document.getElementById('item-exchange');
                if (item.symbol.endsWith('.KS') || item.symbol.endsWith('.KQ') || item.exchange === 'KSC' || item.exchange === 'KOE') {
                    exSelect.value = 'KRX';
                } else if (item.exchange === 'NMS' || item.exchange === 'NASDAQ') {
                    exSelect.value = 'NASDAQ';
                } else {
                    exSelect.value = 'NYSE'; 
                }
                
                resultsContainer.style.display = 'none';
                document.getElementById('item-search').value = '';
            };
            resultsContainer.appendChild(div);
        });
    } catch(e) {
        resultsContainer.innerHTML = '<div style="padding:8px;text-align:center;">오류 발생</div>';
    }
}

document.getElementById('btn-search-ticker').addEventListener('click', executeStockSearch);
document.getElementById('item-search').addEventListener('keypress', (e) => {
    if(e.key === 'Enter') {
        e.preventDefault();
        executeStockSearch();
    }
});

async function handleAddItem(e) {
    e.preventDefault();
    const data = {
        name: document.getElementById('item-name').value,
        ticker: document.getElementById('item-ticker').value,
        exchange: document.getElementById('item-exchange').value,
        target_ratio: document.getElementById('item-ratio').value
    };
    
    await fetch(`/api/portfolios/${currentPortfolioId}/items`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });
    closeModal('modal-item');
    // reset form
    document.getElementById('item-name').value = '';
    document.getElementById('item-ticker').value = '';
    document.getElementById('item-search').value = '';
    document.getElementById('item-ratio').value = '';
    
    loadPortfolioDetail(currentPortfolioId);
}

function openEditItemModal(id, name, target_ratio) {
    document.getElementById('edit-item-id').value = id;
    document.getElementById('edit-item-name').value = name;
    document.getElementById('edit-item-ratio').value = target_ratio;
    openModal('modal-edit-item');
}

document.getElementById('form-edit-item').addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = document.getElementById('edit-item-id').value;
    const ratio = document.getElementById('edit-item-ratio').value;
    
    await fetch(`/api/items/${id}`, {
        method: 'PUT',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({target_ratio: ratio})
    });
    closeModal('modal-edit-item');
    loadPortfolioDetail(currentPortfolioId);
});

async function deleteItem(id) {
    const item = dashboardData.items.find(i => i.id === id);
    if (item && item.owned_shares > 0) {
        alert('보유 중인 주식이 남아있어 삭제할 수 없습니다. 모두 매도하여 수량이 0이 된 후에 삭제해 주세요.');
        return;
    }

    if(confirm('정말 이 종목을 삭제하시겠습니까? 관련된 거래내역과 배당금 기록도 모두 삭제됩니다.')) {
        await fetch(`/api/items/${id}`, { method: 'DELETE' });
        loadPortfolioDetail(currentPortfolioId);
    }
}

function populateItemDropdowns() {
    const items = dashboardData.items;
    const txSelect = document.getElementById('tx-item');
    const divSelect = document.getElementById('div-item');
    
    let html = '';
    items.forEach(i => html += `<option value="${i.id}">${i.name} (${i.ticker})</option>`);
    txSelect.innerHTML = html;
    divSelect.innerHTML = html;
}

function toggleTxExchangeRate() {
    const cur = document.getElementById('tx-currency').value;
    document.getElementById('tx-rate-group').style.display = cur === 'USD' ? 'block' : 'none';
}

function toggleDivExchangeRate() {
    const cur = document.getElementById('div-currency').value;
    document.getElementById('div-rate-group').style.display = cur === 'USD' ? 'block' : 'none';
}

function openTransactionModal() {
    if(!dashboardData || dashboardData.items.length === 0) return alert("종목을 먼저 추가하세요.");
    toggleTxExchangeRate();
    openModal('modal-transaction');
}

async function handleAddTransaction(e) {
    e.preventDefault();
    const data = {
        item_id: document.getElementById('tx-item').value,
        type: document.getElementById('tx-type').value,
        date: document.getElementById('tx-date').value,
        currency: document.getElementById('tx-currency').value,
        price_per_share: document.getElementById('tx-price').value,
        shares: document.getElementById('tx-shares').value,
        exchange_rate: document.getElementById('tx-currency').value === 'USD' ? document.getElementById('tx-rate').value : 1.0,
        memo: ''
    };
    
    await fetch('/api/transactions', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });
    closeModal('modal-transaction');
    loadPortfolioDetail(currentPortfolioId);
}

function openDividendModal() {
    if(!dashboardData || dashboardData.items.length === 0) return alert("종목을 먼저 추가하세요.");
    toggleDivExchangeRate();
    openModal('modal-dividend');
}

async function handleAddDividend(e) {
    e.preventDefault();
    const data = {
        item_id: document.getElementById('div-item').value,
        date: document.getElementById('div-date').value,
        currency: document.getElementById('div-currency').value,
        amount: document.getElementById('div-amount').value,
        exchange_rate: document.getElementById('div-currency').value === 'USD' ? document.getElementById('div-rate').value : 1.0
    };
    
    await fetch('/api/dividends', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    });
    closeModal('modal-dividend');
    loadPortfolioDetail(currentPortfolioId);
}

function openPurchaseHelper() {
    if(!dashboardData || dashboardData.items.length === 0) return alert("종목을 먼저 추가하세요.");
    document.getElementById('helper-tbody').innerHTML = '<tr><td colspan="3" style="text-align:center;">금액을 입력하고 계산을 누르세요.</td></tr>';
    document.getElementById('helper-amount').value = '';
    openModal('modal-helper');
}

async function calculatePurchaseHelper() {
    const amount = document.getElementById('helper-amount').value;
    if(!amount || amount <= 0) return;
    
    const tbody = document.getElementById('helper-tbody');
    tbody.innerHTML = '<tr><td colspan="3" style="text-align:center;">계산 중... (주가 조회)</td></tr>';
    
    try {
        const res = await fetch('/api/purchase/analyze', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                portfolio_id: currentPortfolioId,
                total_amount: amount
            })
        });
        const results = await res.json();
        
        tbody.innerHTML = '';
        results.forEach(r => {
            let priceStr = '';
            if (r.exchange === 'KRX') {
                priceStr = `₩ ${r.current_price.toLocaleString('ko-KR', {maximumFractionDigits:0})}`;
            } else {
                priceStr = `$ ${r.current_price.toLocaleString('en-US', {maximumFractionDigits:2})} <br><span style="font-size:0.8rem; color:var(--text-secondary)">(₩ ${(r.current_price * dashboardData.current_exchange_rate).toLocaleString('ko-KR', {maximumFractionDigits:0})})</span>`;
            }
            
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${r.name}<br><span style="font-size:0.8rem;color:var(--text-secondary)">${r.ticker}</span></td>
                <td>${priceStr}</td>
                <td>₩ ${Math.round(r.target_amount_krw).toLocaleString()}</td>
                <td style="font-weight:bold; color:var(--success-color)">${r.recommended_shares} 주</td>
            `;
            tbody.appendChild(tr);
        });
    } catch(e) { console.error(e); }
}

async function deleteCurrentPortfolio() {
    if(confirm('정말 포트폴리오를 삭제하시겠습니까? 관련 데이터가 모두 지워집니다.')) {
        await fetch(`/api/portfolios/${currentPortfolioId}`, { method: 'DELETE' });
        showView('home');
        loadPortfolios();
    }
}

async function openRebalanceHelper() {
    if(!dashboardData || dashboardData.items.length === 0) return alert("종목을 먼저 추가하세요.");
    openModal('modal-rebalance-calc');
    
    const tbody = document.getElementById('rebalance-calc-tbody');
    tbody.innerHTML = '<tr><td colspan="3" style="text-align:center;">계산 중... (주가 조회)</td></tr>';
    
    try {
        const res = await fetch(`/api/rebalance/analyze/${currentPortfolioId}`);
        const results = await res.json();
        
        tbody.innerHTML = '';
        if(results.length === 0) {
            tbody.innerHTML = '<tr><td colspan="3" style="text-align:center;">리밸런싱할 항목이 없습니다.</td></tr>';
            return;
        }
        
        results.forEach(r => {
            let priceStr = '';
            if (r.exchange === 'KRX') {
                priceStr = `₩ ${r.current_price.toLocaleString('ko-KR', {maximumFractionDigits:0})}`;
            } else {
                priceStr = `$ ${r.current_price.toLocaleString('en-US', {maximumFractionDigits:2})} <br><span style="font-size:0.8rem; color:var(--text-secondary)">(₩ ${(r.current_price * dashboardData.current_exchange_rate).toLocaleString('ko-KR', {maximumFractionDigits:0})})</span>`;
            }

            const tr = document.createElement('tr');
            let actionHtml = '';
            if(r.action === 'BUY') {
                actionHtml = `<span style="color: var(--success-color); font-weight: bold;">매수 ${r.recommended_shares}주</span>`;
            } else if(r.action === 'SELL') {
                actionHtml = `<span style="color: var(--danger-color); font-weight: bold;">매도 ${r.recommended_shares}주</span>`;
            } else {
                actionHtml = `<span style="color: var(--text-secondary);">유지</span>`;
            }
            
            tr.innerHTML = `
                <td>${r.name}<br><span style="font-size:0.8rem;color:var(--text-secondary)">${r.ticker}</span></td>
                <td>${priceStr}</td>
                <td>₩ ${Math.round(r.target_value_krw).toLocaleString()}</td>
                <td>${actionHtml}</td>
            `;
            tbody.appendChild(tr);
        });
    } catch(e) { 
        tbody.innerHTML = '<tr><td colspan="3" style="text-align:center;">오류가 발생했습니다.</td></tr>';
        console.error(e); 
    }
}

function openRecordRebalance() {
    if(!currentPortfolioId) return;
    document.getElementById('record-rebalance-date').value = new Date().toISOString().split('T')[0];
    openModal('modal-record-rebalance');
}

document.getElementById('form-record-rebalance').addEventListener('submit', async (e) => {
    e.preventDefault();
    const dateStr = document.getElementById('record-rebalance-date').value;
    try {
        await fetch(`/api/portfolios/${currentPortfolioId}/rebalance`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({date: dateStr})
        });
        closeModal('modal-record-rebalance');
        loadPortfolios();
        loadPortfolioDetail(currentPortfolioId);
    } catch(e) {
        console.error(e);
    }
});
