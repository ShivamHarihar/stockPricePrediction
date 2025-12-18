# StockAI Predictor Website

A professional website that showcases and integrates the Stock Price Prediction system using LSTM neural networks.

## 🌟 Features

- **Modern Design**: Responsive Bootstrap 5 design with custom CSS
- **Interactive Predictor**: Real-time stock price predictions
- **API Integration**: Seamless integration with Flask backend
- **Charts & Visualizations**: Interactive charts using Chart.js
- **Technical Analysis**: Comprehensive technical indicators display
- **Export Functionality**: Download predictions as CSV
- **Mobile Responsive**: Works perfectly on all devices

## 🚀 Quick Start

### Prerequisites

1. **Flask API Running**: Make sure your Flask API is running on `http://127.0.0.1:5000`
2. **Python 3.7+**: For the website server
3. **Modern Browser**: Chrome, Firefox, Safari, or Edge

### Installation

1. **Navigate to website directory**:
   ```bash
   cd website
   ```

2. **Install required Python packages**:
   ```bash
   pip install requests
   ```

3. **Start the website server**:
   ```bash
   python server.py
   ```

4. **Open your browser**:
   - The website will automatically open at `http://localhost:8080`
   - Or manually navigate to `http://localhost:8080`

## 📁 File Structure

```
website/
├── index.html          # Main website HTML
├── css/
│   └── style.css      # Custom CSS styles
├── js/
│   └── main.js        # JavaScript functionality
├── server.py          # HTTP server with API proxy
└── README.md          # This file
```

## 🔧 Configuration

### API Integration

The website automatically proxies API requests to your Flask backend:

- **Health Check**: `GET /api/health`
- **Predictions**: `POST /api/predict`
- **Historical Data**: `GET /api/historical/<symbol>`
- **Company Info**: `GET /api/company/<symbol>`

### Customization

#### Change API URL

Edit `js/main.js` and update the `API_BASE_URL`:

```javascript
const API_BASE_URL = 'http://your-api-url:port';
```

#### Modify Styling

Edit `css/style.css` to customize:
- Colors and themes
- Layout and spacing
- Animations and effects
- Responsive breakpoints

#### Add Features

Edit `js/main.js` to add:
- New API endpoints
- Additional charts
- Custom functionality
- Third-party integrations

## 🎨 Design Features

### Color Scheme
- **Primary**: Blue (#0d6efd)
- **Success**: Green (#198754)
- **Warning**: Yellow (#ffc107)
- **Danger**: Red (#dc3545)
- **Info**: Cyan (#0dcaf0)

### Components
- **Hero Section**: Gradient background with animated chart
- **Stats Section**: Animated counters
- **Prediction Form**: Interactive form with validation
- **Results Display**: Charts and tables
- **Feature Cards**: Hover effects and icons
- **Responsive Design**: Mobile-first approach

## 📱 Responsive Design

The website is fully responsive and works on:
- **Desktop**: Full feature set
- **Tablet**: Optimized layout
- **Mobile**: Touch-friendly interface

## 🔌 API Integration

### Prediction Request

```javascript
const response = await fetch('/api/predict', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        symbol: 'AAPL',
        days: 30,
        include_confidence: true
    })
});
```

### Response Format

```json
{
    "symbol": "AAPL",
    "current_price": 150.25,
    "predictions": [
        {
            "date": "2025-09-10",
            "predicted_price": 151.20
        }
    ],
    "confidence": 0.78,
    "model_info": {
        "type": "LSTM",
        "sequence_length": 60,
        "features_used": 55
    }
}
```

## 🚀 Deployment

### Local Development

1. Start Flask API: `python app.py`
2. Start website server: `python website/server.py`
3. Open browser: `http://localhost:8080`

### Production Deployment

#### Option 1: Static Hosting

1. **Build static files**:
   ```bash
   # Copy files to your web server
   cp -r website/* /var/www/html/
   ```

2. **Configure web server** (Nginx/Apache):
   ```nginx
   location /api/ {
       proxy_pass http://127.0.0.1:5000;
   }
   ```

#### Option 2: Cloud Hosting

1. **Netlify/Vercel**: Upload files and configure API proxy
2. **AWS S3**: Static hosting with CloudFront
3. **GitHub Pages**: Free hosting with custom domain

## 🛠️ Development

### Adding New Features

1. **New API Endpoint**:
   ```javascript
   async function newFeature() {
       const response = await fetch('/api/new-endpoint');
       return await response.json();
   }
   ```

2. **New Chart**:
   ```javascript
   function createNewChart(data) {
       const ctx = document.getElementById('newChart');
       new Chart(ctx, {
           type: 'line',
           data: data,
           options: options
       });
   }
   ```

3. **New Section**:
   ```html
   <section id="newSection" class="py-5">
       <div class="container">
           <!-- Content -->
       </div>
   </section>
   ```

### Testing

1. **API Integration**: Test all API endpoints
2. **Responsive Design**: Test on different screen sizes
3. **Browser Compatibility**: Test on different browsers
4. **Performance**: Check loading times and optimization

## 📊 Analytics

### Google Analytics

Add to `index.html`:

```html
<!-- Google Analytics -->
<script async src="https://www.googletagmanager.com/gtag/js?id=GA_MEASUREMENT_ID"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'GA_MEASUREMENT_ID');
</script>
```

### Custom Analytics

Track user interactions:

```javascript
function trackEvent(category, action, label) {
    // Your analytics code
    console.log(`Event: ${category} - ${action} - ${label}`);
}
```

## 🔒 Security

### CORS Configuration

The server includes CORS headers for API access:

```python
self.send_header('Access-Control-Allow-Origin', '*')
self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
self.send_header('Access-Control-Allow-Headers', 'Content-Type')
```

### Input Validation

Client-side validation:

```javascript
if (!symbol || !days) {
    showAlert('Please fill in all required fields.', 'danger');
    return;
}
```

## 🐛 Troubleshooting

### Common Issues

1. **API Not Responding**:
   - Check if Flask API is running
   - Verify API URL in `main.js`
   - Check network connectivity

2. **Charts Not Displaying**:
   - Check Chart.js CDN
   - Verify data format
   - Check browser console for errors

3. **Styling Issues**:
   - Check CSS file loading
   - Verify Bootstrap CDN
   - Check for CSS conflicts

### Debug Mode

Enable debug logging:

```javascript
const DEBUG = true;

function debugLog(message) {
    if (DEBUG) {
        console.log(`[DEBUG] ${message}`);
    }
}
```

## 📞 Support

For issues and questions:

1. **Check the logs**: Browser console and server logs
2. **Test API directly**: Use curl or Postman
3. **Verify configuration**: Check all URLs and settings
4. **Check dependencies**: Ensure all libraries are loaded

## 🎯 Future Enhancements

- [ ] Real-time data streaming
- [ ] Advanced charting options
- [ ] User authentication
- [ ] Portfolio management
- [ ] Social sharing
- [ ] Dark mode theme
- [ ] PWA support
- [ ] Offline functionality

---

**Happy Predicting! 🚀📈**







