# 🚀 Render Deployment Guide

This guide will help you deploy the Stock Price Prediction System to Render.

## Prerequisites

1. **Render Account**: Sign up at [render.com](https://render.com)
2. **GitHub Repository**: Push your code to GitHub
3. **Model Files**: Ensure your model is trained locally first

## Deployment Options

### Option 1: Deploy Flask API Only (Recommended)

This is the simplest deployment option for the Flask API.

#### Step 1: Connect Repository

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Select the repository containing this project

#### Step 2: Configure Service

**Basic Settings:**
- **Name**: `stock-predictor-api`
- **Environment**: `Python 3`
- **Region**: Choose closest to your users
- **Branch**: `main` (or your default branch)

**Build & Deploy:**
- **Build Command**: `pip install -r requirements.txt && python train_model.py --symbol AAPL --period 2y`
- **Start Command**: `gunicorn --bind 0.0.0.0:$PORT app:app`

**Environment Variables:**
```
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
PORT=10000
MODEL_PATH=models/lstm_model.h5
SCALER_PATH=models/scaler.pkl
FEATURE_SCALER_PATH=models/feature_scaler.pkl
LOG_LEVEL=INFO
```

#### Step 3: Deploy

1. Click "Create Web Service"
2. Wait for build to complete (5-10 minutes)
3. Your API will be available at `https://your-app-name.onrender.com`

### Option 2: Deploy Both Flask API and Streamlit Dashboard

Deploy both services using the `render.yaml` configuration.

#### Step 1: Use Blueprint

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click "New +" → "Blueprint"
3. Connect your GitHub repository
4. Select the `render.yaml` file

#### Step 2: Deploy

1. Click "Apply"
2. Render will create both services automatically
3. Wait for both builds to complete

### Option 3: Manual Deployment

If you prefer manual configuration:

#### Flask API Service

1. **New Web Service**
   - Name: `stock-predictor-api`
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt && python train_model.py --symbol AAPL --period 2y`
   - Start Command: `gunicorn --bind 0.0.0.0:$PORT app:app`

2. **Environment Variables:**
   ```
   FLASK_ENV=production
   SECRET_KEY=your-secret-key-here
   PORT=10000
   MODEL_PATH=models/lstm_model.h5
   SCALER_PATH=models/scaler.pkl
   FEATURE_SCALER_PATH=models/feature_scaler.pkl
   LOG_LEVEL=INFO
   ```

#### Streamlit Dashboard Service

1. **New Web Service**
   - Name: `stock-predictor-dashboard`
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `streamlit run streamlit_app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`

2. **Environment Variables:**
   ```
   PORT=10000
   MODEL_PATH=models/lstm_model.h5
   SCALER_PATH=models/scaler.pkl
   FEATURE_SCALER_PATH=models/feature_scaler.pkl
   ```

## Important Notes

### Model Training on Render

The model will be trained during the build process. This means:

1. **First deployment** will take 10-15 minutes (model training)
2. **Subsequent deployments** will be faster if you use `--skip_data_fetch`
3. **Free tier** has build time limits, so consider using a smaller dataset for testing

### Memory Considerations

- **Free tier**: 512MB RAM (may be insufficient for model training)
- **Starter tier**: 512MB RAM
- **Standard tier**: 1GB RAM (recommended for production)

### Build Time Optimization

To reduce build time:

1. **Pre-train model locally** and commit model files
2. **Use smaller dataset** for initial deployment
3. **Skip model training** in build command if models exist

```bash
# Optimized build command
pip install -r requirements.txt && (python train_model.py --symbol AAPL --period 1y || echo "Model training skipped")
```

## Environment Variables

### Required Variables

```bash
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
PORT=10000
```

### Optional Variables

```bash
MODEL_PATH=models/lstm_model.h5
SCALER_PATH=models/scaler.pkl
FEATURE_SCALER_PATH=models/feature_scaler.pkl
LOG_LEVEL=INFO
FLASK_DEBUG=False
```

## Testing Your Deployment

### 1. Health Check

```bash
curl https://your-app-name.onrender.com/api/health
```

Expected response:
```json
{
    "status": "healthy",
    "timestamp": "2024-01-01T12:00:00Z",
    "model_loaded": true
}
```

### 2. Make a Prediction

```bash
curl -X POST https://your-app-name.onrender.com/api/predict \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL", "days": 30}'
```

### 3. Test Web Interface

Visit `https://your-app-name.onrender.com` in your browser.

## Troubleshooting

### Common Issues

#### 1. Build Timeout

**Error**: Build exceeds time limit

**Solution**:
- Use smaller dataset: `--period 1y` instead of `--period 5y`
- Skip model training if models exist
- Upgrade to paid tier for longer build times

#### 2. Memory Issues

**Error**: Out of memory during model training

**Solution**:
- Reduce model complexity
- Use smaller sequence length
- Upgrade to Standard tier (1GB RAM)

#### 3. Model Loading Errors

**Error**: Model files not found

**Solution**:
- Ensure model training completes successfully
- Check file paths in environment variables
- Verify model files are committed to repository

#### 4. Slow Response Times

**Issue**: API responses are slow

**Solution**:
- Enable caching
- Optimize model inference
- Use CDN for static files

### Debugging

#### 1. Check Build Logs

1. Go to your service dashboard
2. Click "Logs" tab
3. Look for error messages during build

#### 2. Check Runtime Logs

1. Go to your service dashboard
2. Click "Logs" tab
3. Monitor runtime logs for errors

#### 3. Test Locally

```bash
# Test with same environment
export FLASK_ENV=production
export PORT=5000
python app.py
```

## Performance Optimization

### 1. Enable Caching

Add to your Flask app:

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@cache.memoize(timeout=300)
def get_historical_data(symbol, period):
    # Expensive operation
    pass
```

### 2. Optimize Model Loading

```python
# Load model once at startup
model = None

def get_model():
    global model
    if model is None:
        model = LSTMPredictor()
        model.load_model()
    return model
```

### 3. Use Background Tasks

For long-running operations:

```python
from celery import Celery

celery = Celery('stock-predictor')

@celery.task
def train_model_task(symbol, period):
    # Train model in background
    pass
```

## Scaling

### Horizontal Scaling

1. **Multiple Instances**: Render automatically handles load balancing
2. **Database**: Use external database for shared state
3. **Caching**: Use Redis for distributed caching

### Vertical Scaling

1. **Upgrade Plan**: Move to Standard or Pro tier
2. **More RAM**: Better for model training and inference
3. **Faster CPU**: Improved model performance

## Monitoring

### 1. Render Metrics

- **Response Time**: Monitor API response times
- **Error Rate**: Track failed requests
- **Memory Usage**: Monitor memory consumption

### 2. Custom Monitoring

```python
import time
from functools import wraps

def monitor_performance(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        # Log performance metrics
        logger.info(f"{func.__name__} took {end_time - start_time:.2f} seconds")
        return result
    return wrapper
```

## Security

### 1. Environment Variables

- Never commit secrets to repository
- Use Render's environment variable system
- Rotate secrets regularly

### 2. API Security

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/predict')
@limiter.limit("10 per minute")
def predict():
    # Rate limited endpoint
    pass
```

## Cost Optimization

### Free Tier Limits

- **750 hours/month** of service time
- **512MB RAM**
- **Build time limits**
- **Sleep after inactivity**

### Paid Tier Benefits

- **Always-on service**
- **More RAM and CPU**
- **Longer build times**
- **Better performance**

## Support

### Render Support

- **Documentation**: [render.com/docs](https://render.com/docs)
- **Community**: [community.render.com](https://community.render.com)
- **Status**: [status.render.com](https://status.render.com)

### Project Support

- **Issues**: GitHub Issues
- **Documentation**: README.md and DOCS.md
- **Email**: support@stockpredictor.com

---

**Happy Deploying! 🚀**







