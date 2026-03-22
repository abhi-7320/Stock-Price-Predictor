document.addEventListener('DOMContentLoaded', () => {
    const tickerInput = document.getElementById('tickerInput');
    const predictBtn = document.getElementById('predictBtn');
    const resultsSection = document.getElementById('results');
    const loader = document.getElementById('loader');
    const errorMessage = document.getElementById('errorMessage');

    // Load and populate tickers
    let tickersData = [];
    loadTickers();

    async function loadTickers() {
        try {
            const response = await fetch('tickers.json');
            tickersData = await response.json();
            const datalist = document.getElementById('tickerList');
            
            // Populate datalist with popular options initially
            tickersData.forEach(item => {
                const option = document.createElement('option');
                option.value = item.s;
                option.textContent = `${item.s} - ${item.n}`;
                datalist.appendChild(option);
            });
        } catch (err) {
            console.error('Failed to load tickers:', err);
        }
    }

    predictBtn.addEventListener('click', () => {
        const value = tickerInput.value.trim();
        // Extract ticker from "TICKER - Name" format if selected from datalist
        const ticker = value.split(' ')[0].toUpperCase();
        if (ticker) {
            fetchPrediction(ticker);
        }
    });

    tickerInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            const value = tickerInput.value.trim();
            const ticker = value.split(' ')[0].toUpperCase();
            if (ticker) {
                fetchPrediction(ticker);
            }
        }
    });

    let stockChart = null;

    async function fetchPrediction(ticker) {
        showLoader();
        hideError();
        resultsSection.classList.add('results-hidden');

        try {
            const response = await fetch(`http://127.0.0.1:8000/api/predict/${ticker}`);
            
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || `Server error (${response.status})`);
            }

            const data = await response.json();
            
            // Ensure numeric values for formatting
            data.current_price = Number(data.current_price) || 0;
            data.predicted_price = Number(data.predicted_price) || 0;
            data.history = data.history.map(h => ({
                ...h,
                price: Number(h.price) || 0
            }));

            displayResults(data);
        } catch (err) {
            console.error(err);
            if (err.message.includes('Failed to fetch') || err.message.includes('NetworkError')) {
                showError(`Backend Unreachable. Please ensure 'python main.py' is running. <button onclick="simulatePrediction('${ticker}')" style="background: var(--accent); color: white; border: none; padding: 5px 10px; border-radius: 5px; cursor: pointer; margin-left: 10px;">Simulation Mode</button>`);
            } else {
                showError(err.message);
            }
        } finally {
            hideLoader();
        }
    }

    // Fallback: Simulation mode if backend fails
    window.simulatePrediction = function(ticker) {
        hideError();
        showLoader();
        
        setTimeout(() => {
            const current = (Math.random() * 500 + 100);
            const predicted = current * (1 + (Math.random() * 0.1 - 0.05));
            const mockData = {
                ticker: ticker.toUpperCase(),
                current_price: current,
                predicted_price: predicted,
                prediction_date: new Date(Date.now() + 86400000).toISOString().split('T')[0],
                trend: predicted > current ? "up" : "down",
                history: Array.from({length: 30}, (_, i) => ({
                    date: new Date(Date.now() - (30 - i) * 86400000).toISOString().split('T')[0],
                    price: current * (1 + (Math.random() * 0.2 - 0.1))
                }))
            };
            displayResults(mockData);
            hideLoader();
        }, 800);
    };

    function displayResults(data) {
        document.getElementById('resTicker').textContent = data.ticker;
        document.getElementById('resCurrent').textContent = `$${data.current_price.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        document.getElementById('resPredicted').textContent = `$${data.predicted_price.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        
        const trendEl = document.getElementById('resTrend');
        trendEl.textContent = data.trend === 'up' ? '↗ Expected Increase' : '↘ Expected Decrease';
        trendEl.className = `trend-indicator ${data.trend === 'up' ? 'trend-up' : 'trend-down'}`;

        updateChart(data);
        resultsSection.classList.remove('results-hidden');
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }

    function updateChart(data) {
        const ctx = document.getElementById('stockChart').getContext('2d');
        
        const labels = data.history.map(item => item.date);
        const prices = data.history.map(item => item.price);
        
        // Add prediction point
        labels.push(data.prediction_date);
        const predictData = new Array(prices.length).fill(null);
        predictData[prices.length - 1] = prices[prices.length - 1]; // Connect to last known price
        predictData.push(data.predicted_price);

        if (stockChart) {
            stockChart.destroy();
        }

        // Create gradient for history
        const historyGradient = ctx.createLinearGradient(0, 0, 0, 400);
        historyGradient.addColorStop(0, 'rgba(0, 242, 254, 0.4)');
        historyGradient.addColorStop(1, 'rgba(0, 242, 254, 0)');

        stockChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Price History',
                        data: prices,
                        borderColor: '#00f2fe',
                        backgroundColor: historyGradient,
                        borderWidth: 3,
                        pointRadius: 0,
                        pointHoverRadius: 6,
                        fill: true,
                        tension: 0.3
                    },
                    {
                        label: 'Prediction',
                        data: predictData,
                        borderColor: '#ff007a',
                        borderWidth: 3,
                        borderDash: [5, 5],
                        pointRadius: 5,
                        pointBackgroundColor: '#ff007a',
                        pointHoverRadius: 8,
                        fill: false,
                        tension: 0
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        backgroundColor: 'rgba(10, 10, 30, 0.9)',
                        titleColor: '#fff',
                        bodyColor: '#fff',
                        borderColor: 'rgba(255, 255, 255, 0.1)',
                        borderWidth: 1,
                        padding: 12,
                        displayColors: false,
                        callbacks: {
                            label: function(context) {
                                return ` $${context.parsed.y.toLocaleString()}`;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: '#a0a0c0', maxRotation: 45, minRotation: 45 }
                    },
                    y: {
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: { color: '#a0a0c0' }
                    }
                }
            }
        });
    }

    function showLoader() { loader.classList.remove('hidden'); }
    function hideLoader() { loader.classList.add('hidden'); }
    function showError(msg) { errorMessage.textContent = msg; errorMessage.classList.remove('error-hidden'); }
    function hideError() { errorMessage.classList.add('error-hidden'); }
});
