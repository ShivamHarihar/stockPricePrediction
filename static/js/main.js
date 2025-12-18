/**
 * Main JavaScript file for Stock Price Prediction System
 * Handles API calls, UI interactions, and data visualization
 */

// Global variables
let currentChart = null;
let currentSymbol = null;
let currentPredictions = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    console.log('Stock Price Prediction System initialized');
    
    // Check if we're on the index page
    if (document.getElementById('prediction-form')) {
        initializeIndexPage();
    }
    
    // Check if we're on the about page
    if (document.getElementById('about-content')) {
        initializeAboutPage();
    }
    
    // Initialize common functionality
    initializeCommonFeatures();
});

/**
 * Initialize index page specific functionality
 */
function initializeIndexPage() {
    console.log('Initializing index page');
    
    // Check model status
    checkModelStatus();
    
    // Load symbol suggestions
    loadSymbolSuggestions();
    
    // Setup form handlers
    setupFormHandlers();
    
    // Setup quick action handlers
    setupQuickActionHandlers();
    
    // Add keyboard shortcuts
    setupKeyboardShortcuts();
}

/**
 * Initialize about page specific functionality
 */
function initializeAboutPage() {
    console.log('Initializing about page');
    
    // Add smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Add animation classes to elements
    addAnimationClasses();
}

/**
 * Initialize common features across all pages
 */
function initializeCommonFeatures() {
    // Setup toast notifications
    setupToastNotifications();
    
    // Setup loading overlay
    setupLoadingOverlay();
    
    // Setup responsive navigation
    setupResponsiveNavigation();
    
    // Add smooth transitions
    addSmoothTransitions();
}

/**
 * Check model status and update UI
 */
function checkModelStatus() {
    const statusElement = document.getElementById('model-status');
    if (!statusElement) return;
    
    fetch('/api/health')
        .then(response => response.json())
        .then(data => {
            if (data.model_loaded) {
                statusElement.innerHTML = '<i class="fas fa-check-circle text-success me-1"></i>Model Ready';
                statusElement.className = 'navbar-text text-success';
            } else {
                statusElement.innerHTML = '<i class="fas fa-exclamation-triangle text-warning me-1"></i>Model Loading';
                statusElement.className = 'navbar-text text-warning';
            }
        })
        .catch(error => {
            console.error('Error checking model status:', error);
            statusElement.innerHTML = '<i class="fas fa-times-circle text-danger me-1"></i>Model Error';
            statusElement.className = 'navbar-text text-danger';
        });
}

/**
 * Load symbol suggestions for the modal
 */
function loadSymbolSuggestions() {
    const container = document.getElementById('symbol-suggestions');
    if (!container) return;
    
    fetch('/api/symbols')
        .then(response => response.json())
        .then(data => {
            container.innerHTML = '';
            data.symbols.forEach(symbol => {
                const col = document.createElement('div');
                col.className = 'col-3 mb-2';
                col.innerHTML = `
                    <button class="btn btn-outline-primary btn-sm w-100 symbol-btn" 
                            data-symbol="${symbol}">${symbol}</button>
                `;
                container.appendChild(col);
            });
            
            // Add click handlers
            document.querySelectorAll('.symbol-btn').forEach(btn => {
                btn.addEventListener('click', function() {
                    const symbolInput = document.getElementById('symbol');
                    if (symbolInput) {
                        symbolInput.value = this.dataset.symbol;
                        symbolInput.dispatchEvent(new Event('input')); // Trigger validation
                    }
                    const modal = bootstrap.Modal.getInstance(document.getElementById('symbol-suggestions-modal'));
                    if (modal) {
                        modal.hide();
                    }
                });
            });
        })
        .catch(error => {
            console.error('Error loading symbol suggestions:', error);
            showToast('Failed to load symbol suggestions', 'error');
        });
}

/**
 * Setup form handlers
 */
function setupFormHandlers() {
    const form = document.getElementById('prediction-form');
    if (!form) return;
    
    // Form submission
    form.addEventListener('submit', handlePrediction);
    
    // Real-time validation
    const symbolInput = document.getElementById('symbol');
    const daysInput = document.getElementById('days');
    
    if (symbolInput) {
        symbolInput.addEventListener('input', validateSymbol);
        symbolInput.addEventListener('blur', validateSymbol);
    }
    
    if (daysInput) {
        daysInput.addEventListener('input', validateDays);
        daysInput.addEventListener('blur', validateDays);
    }
    
    // Symbol suggestions button
    const suggestionsBtn = document.getElementById('symbol-suggestions-btn');
    if (suggestionsBtn) {
        suggestionsBtn.addEventListener('click', function() {
            const modal = new bootstrap.Modal(document.getElementById('symbol-suggestions-modal'));
            modal.show();
        });
    }
}

/**
 * Setup quick action handlers
 */
function setupQuickActionHandlers() {
    // View historical data
    const viewHistoricalBtn = document.getElementById('view-historical');
    if (viewHistoricalBtn) {
        viewHistoricalBtn.addEventListener('click', viewHistoricalData);
    }
    
    // Download data
    const downloadBtn = document.getElementById('download-data');
    if (downloadBtn) {
        downloadBtn.addEventListener('click', downloadData);
    }
    
    // View features
    const viewFeaturesBtn = document.getElementById('view-features');
    if (viewFeaturesBtn) {
        viewFeaturesBtn.addEventListener('click', viewFeatures);
    }
    
    // Download predictions
    const downloadPredictionsBtn = document.getElementById('download-predictions');
    if (downloadPredictionsBtn) {
        downloadPredictionsBtn.addEventListener('click', downloadPredictions);
    }
    
    // Share results
    const shareResultsBtn = document.getElementById('share-results');
    if (shareResultsBtn) {
        shareResultsBtn.addEventListener('click', shareResults);
    }
}

/**
 * Setup keyboard shortcuts
 */
function setupKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + Enter to submit form
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            const form = document.getElementById('prediction-form');
            if (form) {
                e.preventDefault();
                form.dispatchEvent(new Event('submit'));
            }
        }
        
        // Escape to close modals
        if (e.key === 'Escape') {
            const modals = document.querySelectorAll('.modal.show');
            modals.forEach(modal => {
                const bsModal = bootstrap.Modal.getInstance(modal);
                if (bsModal) {
                    bsModal.hide();
                }
            });
        }
    });
}

/**
 * Validate symbol input
 */
function validateSymbol() {
    const input = document.getElementById('symbol');
    if (!input) return;
    
    const symbol = input.value.trim().toUpperCase();
    const isValid = /^[A-Z]{1,5}$/.test(symbol);
    
    if (symbol && !isValid) {
        input.classList.add('is-invalid');
        showFieldError(input, 'Please enter a valid stock symbol (1-5 letters)');
    } else {
        input.classList.remove('is-invalid');
        hideFieldError(input);
    }
}

/**
 * Validate days input
 */
function validateDays() {
    const input = document.getElementById('days');
    if (!input) return;
    
    const days = parseInt(input.value);
    const isValid = days >= 1 && days <= 365;
    
    if (input.value && !isValid) {
        input.classList.add('is-invalid');
        showFieldError(input, 'Please enter a number between 1 and 365');
    } else {
        input.classList.remove('is-invalid');
        hideFieldError(input);
    }
}

/**
 * Show field error message
 */
function showFieldError(input, message) {
    hideFieldError(input);
    
    const errorDiv = document.createElement('div');
    errorDiv.className = 'invalid-feedback';
    errorDiv.textContent = message;
    
    input.parentNode.appendChild(errorDiv);
}

/**
 * Hide field error message
 */
function hideFieldError(input) {
    const errorDiv = input.parentNode.querySelector('.invalid-feedback');
    if (errorDiv) {
        errorDiv.remove();
    }
}

/**
 * Handle prediction form submission
 */
function handlePrediction(event) {
    event.preventDefault();
    
    const symbol = document.getElementById('symbol').value.trim().toUpperCase();
    const days = parseInt(document.getElementById('days').value);
    const includeConfidence = document.getElementById('include-confidence').checked;
    
    // Validate inputs
    if (!symbol || !days) {
        showToast('Please fill in all required fields', 'error');
        return;
    }
    
    if (!/^[A-Z]{1,5}$/.test(symbol)) {
        showToast('Please enter a valid stock symbol', 'error');
        return;
    }
    
    if (days < 1 || days > 365) {
        showToast('Please enter a valid number of days (1-365)', 'error');
        return;
    }
    
    // Store current symbol
    currentSymbol = symbol;
    
    // Show loading
    showLoading('Generating predictions...');
    
    // Make API request
    const requestData = {
        symbol: symbol,
        days: days,
        include_confidence: includeConfidence
    };
    
    fetch('/api/predict', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(requestData)
    })
    .then(response => {
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return response.json();
    })
    .then(data => {
        hideLoading();
        if (data.error) {
            showToast(data.error, 'error');
        } else {
            currentPredictions = data;
            displayPredictionResults(data);
            loadCompanyInfo(symbol);
            showToast('Prediction completed successfully!', 'success');
        }
    })
    .catch(error => {
        hideLoading();
        console.error('Prediction error:', error);
        showToast('Error making prediction: ' + error.message, 'error');
    });
}

/**
 * Display prediction results
 */
function displayPredictionResults(data) {
    // Hide welcome card and show results
    const welcomeCard = document.getElementById('welcome-card');
    const resultsCard = document.getElementById('results-card');
    
    if (welcomeCard) welcomeCard.style.display = 'none';
    if (resultsCard) resultsCard.style.display = 'block';
    
    // Update summary
    updatePredictionSummary(data);
    
    // Create chart
    createPredictionChart(data);
    
    // Update table
    updatePredictionTable(data);
    
    // Add animation
    if (resultsCard) {
        resultsCard.classList.add('fade-in');
    }
}

/**
 * Update prediction summary
 */
function updatePredictionSummary(data) {
    const summary = document.getElementById('prediction-summary');
    if (!summary) return;
    
    const currentPrice = data.current_price;
    const finalPrice = data.predictions[data.predictions.length - 1].predicted_price;
    const change = finalPrice - currentPrice;
    const changePercent = (change / currentPrice) * 100;
    
    summary.innerHTML = `
        <div class="col-md-3 mb-3">
            <div class="text-center p-3 border rounded">
                <h6 class="text-muted mb-2">Current Price</h6>
                <h4 class="text-primary mb-0">$${currentPrice.toFixed(2)}</h4>
            </div>
        </div>
        <div class="col-md-3 mb-3">
            <div class="text-center p-3 border rounded">
                <h6 class="text-muted mb-2">Final Prediction</h6>
                <h4 class="text-success mb-0">$${finalPrice.toFixed(2)}</h4>
            </div>
        </div>
        <div class="col-md-3 mb-3">
            <div class="text-center p-3 border rounded">
                <h6 class="text-muted mb-2">Total Change</h6>
                <h4 class="${change >= 0 ? 'text-success' : 'text-danger'} mb-0">
                    $${change.toFixed(2)}
                </h4>
            </div>
        </div>
        <div class="col-md-3 mb-3">
            <div class="text-center p-3 border rounded">
                <h6 class="text-muted mb-2">Change %</h6>
                <h4 class="${change >= 0 ? 'text-success' : 'text-danger'} mb-0">
                    ${changePercent.toFixed(2)}%
                </h4>
            </div>
        </div>
    `;
}

/**
 * Create prediction chart
 */
function createPredictionChart(data) {
    const canvas = document.getElementById('prediction-chart');
    if (!canvas) return;
    
    // Destroy existing chart
    if (currentChart) {
        currentChart.destroy();
    }
    
    const ctx = canvas.getContext('2d');
    const labels = data.predictions.map(p => {
        const date = new Date(p.date);
        return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    });
    const prices = data.predictions.map(p => p.predicted_price);
    
    currentChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Predicted Price',
                data: prices,
                borderColor: 'rgb(75, 192, 192)',
                backgroundColor: 'rgba(75, 192, 192, 0.1)',
                tension: 0.4,
                fill: true,
                pointBackgroundColor: 'rgb(75, 192, 192)',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: `${data.symbol} Price Prediction (${data.days_predicted} days)`,
                    font: {
                        size: 16,
                        weight: 'bold'
                    }
                },
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    callbacks: {
                        label: function(context) {
                            return `Price: $${context.parsed.y.toFixed(2)}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Date'
                    },
                    grid: {
                        display: false
                    }
                },
                y: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Price ($)'
                    },
                    beginAtZero: false,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.1)'
                    }
                }
            },
            interaction: {
                mode: 'nearest',
                axis: 'x',
                intersect: false
            }
        }
    });
}

/**
 * Update prediction table
 */
function updatePredictionTable(data) {
    const tbody = document.getElementById('prediction-table-body');
    if (!tbody) return;
    
    tbody.innerHTML = '';
    
    data.predictions.forEach((pred, index) => {
        const change = pred.predicted_price - data.current_price;
        const changePercent = (change / data.current_price) * 100;
        
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${new Date(pred.date).toLocaleDateString()}</td>
            <td>$${pred.predicted_price.toFixed(2)}</td>
            <td class="${change >= 0 ? 'text-success' : 'text-danger'}">
                $${change.toFixed(2)}
            </td>
            <td class="${change >= 0 ? 'text-success' : 'text-danger'}">
                ${changePercent.toFixed(2)}%
            </td>
        `;
        tbody.appendChild(row);
    });
}

/**
 * Load company information
 */
function loadCompanyInfo(symbol) {
    fetch(`/api/company-info/${symbol}`)
        .then(response => response.json())
        .then(data => {
            if (data.company_info) {
                displayCompanyInfo(data);
            }
        })
        .catch(error => {
            console.error('Error loading company info:', error);
        });
}

/**
 * Display company information
 */
function displayCompanyInfo(data) {
    const card = document.getElementById('company-info-card');
    const content = document.getElementById('company-info-content');
    
    if (!card || !content) return;
    
    const info = data.company_info;
    content.innerHTML = `
        <h6 class="mb-2">${info.name || 'N/A'}</h6>
        <p class="text-muted mb-1 small">
            <strong>Sector:</strong> ${info.sector || 'N/A'}
        </p>
        <p class="text-muted mb-1 small">
            <strong>Industry:</strong> ${info.industry || 'N/A'}
        </p>
        <p class="text-muted mb-1 small">
            <strong>Market Cap:</strong> ${info.market_cap ? 
                formatMarketCap(info.market_cap) : 'N/A'}
        </p>
        <p class="text-muted mb-0 small">
            <strong>Current Price:</strong> $${data.current_price.toFixed(2)}
        </p>
    `;
    
    card.style.display = 'block';
    card.classList.add('fade-in');
}

/**
 * Format market cap
 */
function formatMarketCap(marketCap) {
    if (marketCap >= 1e12) {
        return (marketCap / 1e12).toFixed(2) + 'T';
    } else if (marketCap >= 1e9) {
        return (marketCap / 1e9).toFixed(2) + 'B';
    } else if (marketCap >= 1e6) {
        return (marketCap / 1e6).toFixed(2) + 'M';
    } else {
        return marketCap.toLocaleString();
    }
}

/**
 * View historical data
 */
function viewHistoricalData() {
    const symbol = document.getElementById('symbol')?.value.trim().toUpperCase();
    if (!symbol) {
        showToast('Please enter a stock symbol first', 'warning');
        return;
    }
    
    showLoading('Loading historical data...');
    
    fetch(`/api/historical/${symbol}?period=1y`)
        .then(response => response.json())
        .then(data => {
            hideLoading();
            if (data.error) {
                showToast(data.error, 'error');
            } else {
                displayHistoricalChart(data);
                showToast('Historical data loaded successfully!', 'success');
            }
        })
        .catch(error => {
            hideLoading();
            console.error('Error loading historical data:', error);
            showToast('Error loading historical data: ' + error.message, 'error');
        });
}

/**
 * Display historical chart
 */
function displayHistoricalChart(data) {
    // Hide other cards
    hideAllCards();
    
    // Show historical card
    const card = document.getElementById('historical-card');
    if (card) {
        card.style.display = 'block';
        card.classList.add('fade-in');
    }
    
    // Create chart
    const canvas = document.getElementById('historical-chart');
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    const labels = data.data.map(d => {
        const date = new Date(d.date);
        return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    });
    const prices = data.data.map(d => d.close);
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Close Price',
                data: prices,
                borderColor: 'rgb(54, 162, 235)',
                backgroundColor: 'rgba(54, 162, 235, 0.1)',
                tension: 0.1,
                fill: true,
                pointRadius: 0,
                pointHoverRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: `${data.symbol} Historical Price (${data.period})`,
                    font: {
                        size: 16,
                        weight: 'bold'
                    }
                }
            },
            scales: {
                x: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Date'
                    },
                    grid: {
                        display: false
                    }
                },
                y: {
                    display: true,
                    title: {
                        display: true,
                        text: 'Price ($)'
                    },
                    beginAtZero: false,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.1)'
                    }
                }
            }
        }
    });
}

/**
 * View features
 */
function viewFeatures() {
    const symbol = document.getElementById('symbol')?.value.trim().toUpperCase();
    if (!symbol) {
        showToast('Please enter a stock symbol first', 'warning');
        return;
    }
    
    showLoading('Loading technical features...');
    
    fetch(`/api/features/${symbol}`)
        .then(response => response.json())
        .then(data => {
            hideLoading();
            if (data.error) {
                showToast(data.error, 'error');
            } else {
                displayFeatures(data);
                showToast('Technical features loaded successfully!', 'success');
            }
        })
        .catch(error => {
            hideLoading();
            console.error('Error loading features:', error);
            showToast('Error loading features: ' + error.message, 'error');
        });
}

/**
 * Display features
 */
function displayFeatures(data) {
    // Hide other cards
    hideAllCards();
    
    // Show features card
    const card = document.getElementById('features-card');
    if (card) {
        card.style.display = 'block';
        card.classList.add('fade-in');
    }
    
    // Display features
    const content = document.getElementById('features-content');
    if (!content) return;
    
    content.innerHTML = '';
    
    Object.entries(data.features).forEach(([key, value]) => {
        const col = document.createElement('div');
        col.className = 'col-md-4 mb-3';
        col.innerHTML = `
            <div class="card feature-card h-100">
                <div class="card-body p-3 text-center">
                    <h6 class="card-title text-muted mb-2">${key.replace(/_/g, ' ').toUpperCase()}</h6>
                    <h5 class="text-primary mb-0">${typeof value === 'number' ? value.toFixed(4) : value}</h5>
                </div>
            </div>
        `;
        content.appendChild(col);
    });
}

/**
 * Download data
 */
function downloadData() {
    const symbol = document.getElementById('symbol')?.value.trim().toUpperCase();
    if (!symbol) {
        showToast('Please enter a stock symbol first', 'warning');
        return;
    }
    
    window.open(`/api/download/${symbol}?period=1y`, '_blank');
    showToast('Download started!', 'info');
}

/**
 * Download predictions
 */
function downloadPredictions() {
    if (!currentPredictions) {
        showToast('No predictions to download', 'warning');
        return;
    }
    
    // Convert predictions to CSV
    const csvContent = convertToCSV(currentPredictions);
    downloadCSV(csvContent, `${currentSymbol}_predictions.csv`);
    showToast('Predictions downloaded!', 'success');
}

/**
 * Share results
 */
function shareResults() {
    if (!currentPredictions) {
        showToast('No results to share', 'warning');
        return;
    }
    
    const text = `Check out my ${currentPredictions.symbol} stock prediction: ` +
                `Current: $${currentPredictions.current_price.toFixed(2)}, ` +
                `Predicted: $${currentPredictions.predictions[currentPredictions.predictions.length-1].predicted_price.toFixed(2)}`;
    
    if (navigator.share) {
        navigator.share({
            title: 'Stock Prediction Results',
            text: text,
            url: window.location.href
        });
    } else {
        // Fallback: copy to clipboard
        navigator.clipboard.writeText(text).then(() => {
            showToast('Results copied to clipboard!', 'success');
        }).catch(() => {
            showToast('Unable to share results', 'error');
        });
    }
}

/**
 * Convert predictions to CSV
 */
function convertToCSV(data) {
    const headers = ['Date', 'Predicted Price', 'Change', 'Change %'];
    const rows = [headers.join(',')];
    
    data.predictions.forEach(pred => {
        const change = pred.predicted_price - data.current_price;
        const changePercent = (change / data.current_price) * 100;
        
        rows.push([
            pred.date,
            pred.predicted_price.toFixed(2),
            change.toFixed(2),
            changePercent.toFixed(2) + '%'
        ].join(','));
    });
    
    return rows.join('\n');
}

/**
 * Download CSV file
 */
function downloadCSV(content, filename) {
    const blob = new Blob([content], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

/**
 * Hide all cards
 */
function hideAllCards() {
    const cards = ['results-card', 'historical-card', 'features-card', 'welcome-card'];
    cards.forEach(cardId => {
        const card = document.getElementById(cardId);
        if (card) {
            card.style.display = 'none';
            card.classList.remove('fade-in');
        }
    });
}

/**
 * Setup toast notifications
 */
function setupToastNotifications() {
    // Toast will be handled by the showToast function
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    const toastBody = document.getElementById('toast-body');
    
    if (!toast || !toastBody) return;
    
    toastBody.textContent = message;
    
    // Update toast styling based on type
    const toastHeader = toast.querySelector('.toast-header');
    const icon = toastHeader.querySelector('i');
    
    if (icon) {
        icon.className = `fas me-2 ${
            type === 'error' ? 'fa-exclamation-circle text-danger' :
            type === 'warning' ? 'fa-exclamation-triangle text-warning' :
            type === 'success' ? 'fa-check-circle text-success' :
            'fa-info-circle text-primary'
        }`;
    }
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
}

/**
 * Setup loading overlay
 */
function setupLoadingOverlay() {
    // Loading overlay is handled by showLoading and hideLoading functions
}

/**
 * Show loading overlay
 */
function showLoading(message = 'Loading...') {
    const overlay = document.getElementById('loading-overlay');
    const spinner = overlay?.querySelector('p');
    
    if (overlay) {
        overlay.classList.remove('d-none');
        if (spinner) {
            spinner.textContent = message;
        }
    }
}

/**
 * Hide loading overlay
 */
function hideLoading() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) {
        overlay.classList.add('d-none');
    }
}

/**
 * Setup responsive navigation
 */
function setupResponsiveNavigation() {
    // Bootstrap handles responsive navigation
}

/**
 * Add smooth transitions
 */
function addSmoothTransitions() {
    // Add CSS classes for smooth transitions
    const style = document.createElement('style');
    style.textContent = `
        .fade-in {
            animation: fadeIn 0.5s ease-in;
        }
        
        @keyframes fadeIn {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
    `;
    document.head.appendChild(style);
}

/**
 * Add animation classes to elements
 */
function addAnimationClasses() {
    // Add staggered animations to cards
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
        card.classList.add('fade-in');
    });
}

/**
 * Utility function to format numbers
 */
function formatNumber(num, decimals = 2) {
    return num.toLocaleString('en-US', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    });
}

/**
 * Utility function to format currency
 */
function formatCurrency(amount, decimals = 2) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    }).format(amount);
}

/**
 * Utility function to format percentage
 */
function formatPercentage(value, decimals = 2) {
    return `${value.toFixed(decimals)}%`;
}

// Export functions for testing
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        formatNumber,
        formatCurrency,
        formatPercentage,
        convertToCSV
    };
}







