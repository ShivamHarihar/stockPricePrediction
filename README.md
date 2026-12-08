# Stock Price Prediction (LSTM)

An educational project that forecasts stock prices with an LSTM neural network trained on historical prices and technical indicators. It comes with a Flask web app and a Streamlit dashboard. Data comes from Yahoo Finance (yfinance).

## What it does

- **Model:** a 3-layer stacked LSTM (100, 50 and 25 units) with dropout, then Dense 50 and Dense 25 layers and a linear output. Trained with MSE loss, early stopping and learning-rate reduction, up to 100 epochs.
- **Features:** technical indicators such as SMA, EMA, RSI, MACD and Bollinger Bands, plus volume and price features and lag features.
- **Interfaces:** Flask web app with a REST API, Streamlit dashboard, and the model code under `utils/`.
- **Data:** live and historical prices through Yahoo Finance, with caching.

## Quick start

```bash
git clone https://github.com/ShivamHarihar/stockPricePrediction.git
cd stockPricePrediction
pip install -r requirements.txt

# Train on a symbol (defaults: AAPL, 5 years of data, sequence length 60)
python train_model.py --symbol AAPL --period 5y

# Run the Flask app (http://localhost:5000)
python app.py

# Or run the Streamlit dashboard
streamlit run streamlit_app.py
```

Training options: `--symbol`, `--period`, `--sequence_length`, `--tune_hyperparams`, `--skip_data_fetch`.

## API

- `GET /api/health`: health check
- `POST /api/predict`: JSON body such as `{"symbol": "AAPL", "days": 30}`

See `app.py` for the full list of routes and `DOCS.md` for more detail.

## Deployment

The repo includes a `Procfile` and a `render.yaml` for Render. See `RENDER_DEPLOYMENT.md` for the steps.

## Project structure

```
app.py                 Flask app
streamlit_app.py       Streamlit dashboard
train_model.py         Training script
utils/                 Data fetching, feature engineering, model code
templates/, static/    Web UI
DOCS.md                Detailed notes
RENDER_DEPLOYMENT.md   Deploy guide
```

## Model results

No verified benchmark numbers are published here yet. Run `train_model.py` to train on your own symbol and check the metrics it prints. Stock prices are hard to predict and a model that fits history can still do badly on new data.

## Disclaimer

This project is for learning and research only. It is not financial advice. Past performance does not guarantee future results, and all investments carry risk.
