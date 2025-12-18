// Main JavaScript for StockAI Predictor Website

// Global variables
let predictionData = null;
let heroChart = null;
let predictionChart = null;
let aboutChart = null;

// API Configuration
const API_BASE_URL = 'http://127.0.0.1:5000';

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();

    // Smooth-scroll Start Predicting and Learn More buttons if present
    const startBtn = document.querySelector('a[href="#predictor"], .btn-start-predicting');
    if (startBtn) {
        startBtn.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.getElementById('predictor');
            if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
    }
});

function initializeApp() {
    // Initialize charts
    initializeHeroChart();
    initializeAboutChart();
    
    // Initialize event listeners
    initializeEventListeners();
    
    // Initialize animations
    initializeAnimations();
    
    // Initialize tooltips
    initializeTooltips();
    
    console.log('StockAI Predictor initialized successfully');
}

// Initialize event listeners
function initializeEventListeners() {
    // Prediction form
    const predictionForm = document.getElementById('predictionForm');
    if (predictionForm) {
        predictionForm.addEventListener('submit', handlePredictionSubmit);
    }
    
    // Contact form
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', handleContactSubmit);
    }
    
    // Smooth scrolling for navigation links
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
    
    // Navbar scroll effect
    window.addEventListener('scroll', handleNavbarScroll);
    
    // Window resize handler
    window.addEventListener('resize', handleWindowResize);

    // News search
    const newsBtn = document.getElementById('newsSearchBtn');
    if (newsBtn) {
        newsBtn.addEventListener('click', () => loadNews());
    }
    // Quick filter chips
    document.querySelectorAll('.news-chip').forEach(el => {
        el.addEventListener('click', () => {
            const q = el.getAttribute('data-q') || 'stock market';
            const qInput = document.getElementById('newsQuery');
            if (qInput) qInput.value = q;
            loadNews();
        });
    });
    // auto-load default news
    loadNews();
}

// Handle prediction form submission
async function handlePredictionSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const symbol = document.getElementById('symbol').value.toUpperCase();
    const days = parseInt(document.getElementById('days').value);
    const includeConfidence = document.getElementById('includeConfidence').checked;
    const showTechnical = document.getElementById('showTechnical').checked;
    
    // Validate input
    if (!symbol || !days) {
        showAlert('Please fill in all required fields.', 'danger');
        return;
    }
    
    // Show loading spinner
    showLoadingSpinner(true);
    
    try {
        // Make API call
        const response = await fetch(`${API_BASE_URL}/api/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                symbol: symbol,
                days: days,
                include_confidence: includeConfidence
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Store prediction data
        predictionData = data;
        
        // Display results
        displayPredictionResults(data);
        
        // Show success message
        showAlert('Prediction generated successfully!', 'success');
        
    } catch (error) {
        console.error('Prediction error:', error);
        showAlert('Error generating prediction. Please try again.', 'danger');
    } finally {
        showLoadingSpinner(false);
    }
}

// Display prediction results
async function displayPredictionResults(data) {
    // Update result information
    document.getElementById('resultSymbol').textContent = data.symbol;
    document.getElementById('currentPrice').textContent = data.current_price.toFixed(2);
    document.getElementById('predictionDays').textContent = data.days_predicted;
    document.getElementById('confidence').textContent = data.confidence ? 
        (data.confidence * 100).toFixed(1) + '%' : 'N/A';
    document.getElementById('featuresUsed').textContent = data.model_info.features_used;
    document.getElementById('sequenceLength').textContent = data.model_info.sequence_length;
    document.getElementById('lastUpdated').textContent = new Date(data.timestamp).toLocaleString();
    
    // Create prediction chart
    createPredictionChart(data);
    
    // Populate prediction table
    populatePredictionTable(data);
    
    // Show results section
    const resultsSection = document.getElementById('resultsSection');
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

// Create prediction chart
function createPredictionChart(data, technicalSeries = null) {
    const ctx = document.getElementById('predictionChart');
    if (!ctx) return;
    
    // Destroy existing chart
    if (predictionChart) {
        predictionChart.destroy();
    }
    
    // Prepare chart data
    const predDates = data.predictions.map(p => p.date);
    const predPrices = data.predictions.map(p => p.predicted_price);
    
    // Only predicted series
    let labels = [...predDates];
    const datasets = [];
    
    // Predicted series
    datasets.push({
        label: 'Predicted Price',
        data: technicalSeries ? [...new Array(technicalSeries.dates.length).fill(null), ...predPrices] : predPrices,
        borderColor: '#0d6efd',
        backgroundColor: 'rgba(13, 110, 253, 0.1)',
        borderWidth: 3,
        fill: true,
        tension: 0.4,
        pointBackgroundColor: '#0d6efd',
        pointBorderColor: '#ffffff',
        pointBorderWidth: 2,
        pointRadius: 3,
        pointHoverRadius: 5,
        yAxisID: 'y'
    });
    
    // Create new chart
    predictionChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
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

// ----- News -----
async function loadNews() {
    const queryInput = document.getElementById('newsQuery');
    const q = (queryInput?.value || 'stock market').trim();
    const newsList = document.getElementById('newsList');
    const updatedAt = document.getElementById('newsUpdatedAt');
    if (!newsList) return;

    newsList.innerHTML = '<div class="text-center text-muted">Loading news...</div>';
    try {
        const resp = await fetch(`${API_BASE_URL}/api/news?q=${encodeURIComponent(q)}`);
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.error || 'Failed to load news');

        if (!data.items || !data.items.length) {
            newsList.innerHTML = '<div class="text-center text-muted">No news found.</div>';
            return;
        }

        newsList.innerHTML = data.items.slice(0, 9).map(item => newsCard(item)).join('');
        if (updatedAt) updatedAt.textContent = new Date().toLocaleString();
    } catch (e) {
        newsList.innerHTML = `<div class="alert alert-warning">${e.message}</div>`;
    }
}

function newsCard(item) {
    const pub = item.published ? new Date(item.published).toLocaleString() : '';
    const desc = (item.description || '').replace(/<[^>]*>?/gm, '').slice(0, 180) + '...';
    return `
    <div class="col-md-4">
      <div class="card h-100 shadow-sm">
        <div class="card-body d-flex flex-column">
          <div class="d-flex align-items-start mb-2">
            <span class="badge bg-gradient-primary me-2">NEWS</span>
            <h6 class="card-title mb-0">${item.title || ''}</h6>
          </div>
          <p class="card-text text-muted small mb-2">${desc}</p>
          <div class="mt-auto d-flex justify-content-between align-items-center">
            <small class="text-secondary"><i class="far fa-clock me-1"></i>${pub}</small>
            <a class="btn btn-sm btn-primary" href="${item.link}" target="_blank"><i class="fas fa-external-link-alt me-1"></i>Read</a>
          </div>
        </div>
      </div>
    </div>`;
}

// removed indicator helpers as per request

// Populate prediction table
function populatePredictionTable(data) {
    const tableBody = document.getElementById('predictionTable');
    if (!tableBody) return;
    
    tableBody.innerHTML = '';
    
    const currentPrice = data.current_price;
    
    data.predictions.forEach((prediction, index) => {
        const row = document.createElement('tr');
        
        const change = prediction.predicted_price - currentPrice;
        const changePercent = (change / currentPrice) * 100;
        
        const changeClass = change >= 0 ? 'text-success' : 'text-danger';
        const changeIcon = change >= 0 ? 'fas fa-arrow-up' : 'fas fa-arrow-down';
        
        row.innerHTML = `
            <td>${prediction.date}</td>
            <td>$${prediction.predicted_price.toFixed(2)}</td>
            <td class="${changeClass}">
                <i class="${changeIcon} me-1"></i>
                $${Math.abs(change).toFixed(2)}
            </td>
            <td class="${changeClass}">
                ${Math.abs(changePercent).toFixed(2)}%
            </td>
        `;
        
        tableBody.appendChild(row);
    });
}

// Download results as CSV
function downloadResults() {
    if (!predictionData) {
        showAlert('No prediction data to download.', 'warning');
        return;
    }
    
    const csvContent = generateCSV(predictionData);
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${predictionData.symbol}_prediction_${new Date().toISOString().split('T')[0]}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    
    showAlert('Results downloaded successfully!', 'success');
}

// Generate CSV content
function generateCSV(data) {
    let csv = `Stock Symbol,${data.symbol}\n`;
    csv += `Current Price,${data.current_price}\n`;
    csv += `Prediction Days,${data.days_predicted}\n`;
    csv += `Confidence,${data.confidence ? (data.confidence * 100).toFixed(1) + '%' : 'N/A'}\n`;
    csv += `Model Type,${data.model_info.type}\n`;
    csv += `Features Used,${data.model_info.features_used}\n`;
    csv += `Sequence Length,${data.model_info.sequence_length}\n`;
    csv += `Generated,${data.timestamp}\n\n`;
    
    csv += `Date,Predicted Price,Change,Change %\n`;
    
    const currentPrice = data.current_price;
    data.predictions.forEach(prediction => {
        const change = prediction.predicted_price - currentPrice;
        const changePercent = (change / currentPrice) * 100;
        csv += `${prediction.date},${prediction.predicted_price.toFixed(2)},${change.toFixed(2)},${changePercent.toFixed(2)}%\n`;
    });
    
    return csv;
}

// Handle contact form submission
function handleContactSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const name = formData.get('name');
    const email = formData.get('email');
    const subject = formData.get('subject');
    const message = formData.get('message');
    
    // Simulate form submission (replace with actual API call)
    setTimeout(() => {
        showAlert('Thank you for your message! We will get back to you soon.', 'success');
        e.target.reset();
    }, 1000);
}

// Initialize hero chart
function initializeHeroChart() {
    const ctx = document.getElementById('heroChart');
    if (!ctx) return;
    
    // Sample data for hero chart
    const dates = [];
    const prices = [];
    const basePrice = 150;
    
    for (let i = 0; i < 30; i++) {
        const date = new Date();
        date.setDate(date.getDate() - (29 - i));
        dates.push(date.toLocaleDateString());
        prices.push(basePrice + Math.sin(i * 0.2) * 10 + Math.random() * 5);
    }
    
    heroChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: 'Stock Price',
                data: prices,
                borderColor: '#ffffff',
                backgroundColor: 'rgba(255, 255, 255, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#ffffff',
                pointBorderColor: '#ffffff',
                pointBorderWidth: 2,
                pointRadius: 0,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    display: false
                },
                y: {
                    display: false
                }
            },
            elements: {
                point: {
                    radius: 0
                }
            }
        }
    });
}

// Initialize about chart
function initializeAboutChart() {
    const ctx = document.getElementById('aboutChart');
    if (!ctx) return;
    
    aboutChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Accuracy', 'Precision', 'Recall', 'F1-Score'],
            datasets: [{
                data: [95, 92, 88, 90],
                backgroundColor: [
                    '#0d6efd',
                    '#198754',
                    '#ffc107',
                    '#dc3545'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        usePointStyle: true
                    }
                }
            }
        }
    });
}

// Initialize animations
function initializeAnimations() {
    // Animate counters
    animateCounters();
    
    // Intersection Observer for fade-in animations
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in-up');
            }
        });
    });
    
    document.querySelectorAll('.card, .stat-item').forEach(el => {
        observer.observe(el);
    });
}

// Animate counters
function animateCounters() {
    const counters = document.querySelectorAll('[data-count]');
    
    counters.forEach(counter => {
        const target = parseInt(counter.getAttribute('data-count'));
        const duration = 2000; // 2 seconds
        const increment = target / (duration / 16); // 60fps
        let current = 0;
        
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            counter.textContent = Math.floor(current);
        }, 16);
    });
}

// Initialize tooltips
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Handle navbar scroll
function handleNavbarScroll() {
    const navbar = document.querySelector('.navbar');
    if (window.scrollY > 50) {
        navbar.classList.add('navbar-scrolled');
    } else {
        navbar.classList.remove('navbar-scrolled');
    }
}

// Handle window resize
function handleWindowResize() {
    // Resize charts if needed
    if (heroChart) {
        heroChart.resize();
    }
    if (predictionChart) {
        predictionChart.resize();
    }
    if (aboutChart) {
        aboutChart.resize();
    }
}

// Show loading spinner
function showLoadingSpinner(show) {
    const spinner = document.getElementById('loadingSpinner');
    if (spinner) {
        spinner.style.display = show ? 'block' : 'none';
    }
}

// Show alert message
function showAlert(message, type = 'info') {
    // Remove existing alerts
    const existingAlerts = document.querySelectorAll('.alert');
    existingAlerts.forEach(alert => alert.remove());
    
    // Create new alert
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert alert at the top of the page
    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }
}

// Utility functions
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function formatDate(dateString) {
    return new Date(dateString).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

function formatPercentage(value) {
    return (value * 100).toFixed(1) + '%';
}

// API helper functions
async function checkAPIHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/health`);
        const data = await response.json();
        return data.status === 'healthy';
    } catch (error) {
        console.error('API health check failed:', error);
        return false;
    }
}

async function getHistoricalData(symbol) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/historical/${symbol}`);
        return await response.json();
    } catch (error) {
        console.error('Error fetching historical data:', error);
        return null;
    }
}

async function getCompanyInfo(symbol) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/company/${symbol}`);
        return await response.json();
    } catch (error) {
        console.error('Error fetching company info:', error);
        return null;
    }
}

// Export functions for global access
window.downloadResults = downloadResults;
window.formatCurrency = formatCurrency;
window.formatDate = formatDate;
window.formatPercentage = formatPercentage;
