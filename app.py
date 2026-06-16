from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
import numpy as np
import pandas as pd
import joblib
from tensorflow.keras.models import load_model
from sklearn.metrics import mean_squared_error, mean_absolute_error

app = Flask(__name__)
CORS(app)  # enable CORS correctly

# ===== Load model + scaler =====
model = load_model("lstm_model.h5", compile=False)
scaler = joblib.load("scaler.pkl")

# ===== Load dataset =====
data = pd.read_csv("ganapathy_daily_water_real_street_scale.csv")
data['Date'] = pd.to_datetime(data['Date'], dayfirst=True)
data = data.sort_values('Date')

water = data[['Daily_Water_Used_Liters']].values
water_scaled = scaler.transform(water)

window = 30

# ===== Metrics =====
X_test, y_test = [], []

for i in range(len(water_scaled) - window):
    X_test.append(water_scaled[i:i+window])
    y_test.append(water_scaled[i+window])

X_test = np.array(X_test)
y_test = np.array(y_test)

preds = model.predict(X_test, verbose=0)

preds_inv = scaler.inverse_transform(preds)
y_test_inv = scaler.inverse_transform(y_test.reshape(-1,1))

rmse = np.sqrt(mean_squared_error(y_test_inv, preds_inv))
mae = mean_absolute_error(y_test_inv, preds_inv)

mean_actual = np.mean(y_test_inv)
accuracy = max(0, (1 - (rmse / mean_actual)) * 100)

# ===== Forecast function =====
def forecast(days):
    last_seq = water_scaled[-window:]
    predictions = []
    current = last_seq.copy()

    for _ in range(days):
        pred = model.predict(current.reshape(1, window, 1), verbose=0)
        predictions.append(pred[0][0])
        current = np.vstack((current[1:], pred))

    predictions = scaler.inverse_transform(np.array(predictions).reshape(-1,1))
    return predictions.flatten()

# ===== Routes =====

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/result")
def result_page():
    return render_template("result.html")

# --- Raw past data ---
@app.route("/api/past")
def past():
    return jsonify(water.flatten().tolist())

# --- Monthly summary ---
@app.route("/api/past_monthly")
def past_monthly():
    months = int(request.args.get("months", 12))

    df = data.copy()
    df.set_index("Date", inplace=True)

    monthly = df['Daily_Water_Used_Liters'].resample('M').sum()
    monthly = monthly.tail(months)

    return jsonify({
        "labels": monthly.index.strftime("%Y-%m").tolist(),
        "values": monthly.values.tolist()
    })

# --- Specific month view ---
@app.route("/api/month_data")
def month_data():
    month = request.args.get("month")

    df = data.copy()
    df['YearMonth'] = df['Date'].dt.to_period('M').astype(str)

    filtered = df[df['YearMonth'] == month]

    return jsonify({
        "labels": filtered['Date'].dt.strftime("%d").tolist(),
        "values": filtered['Daily_Water_Used_Liters'].tolist()
    })

# --- Compare two months ---
@app.route("/api/month_compare")
def month_compare():
    m1 = request.args.get("m1")
    m2 = request.args.get("m2")

    df = data.copy()
    df['YearMonth'] = df['Date'].dt.to_period('M').astype(str)

    d1 = df[df['YearMonth'] == m1]
    d2 = df[df['YearMonth'] == m2]

    return jsonify({
        "labels": d1['Date'].dt.strftime("%d").tolist(),
        "values1": d1['Daily_Water_Used_Liters'].tolist(),
        "values2": d2['Daily_Water_Used_Liters'].tolist(),
        "m1": m1,
        "m2": m2
    })

# --- Forecast ---
@app.route("/api/forecast")
def forecast_api():
    days = int(request.args.get("days", 30))
    return jsonify(forecast(days).tolist())

# --- Metrics ---
@app.route("/api/metrics")
def metrics():
    return jsonify({
        "accuracy": round(accuracy,2),
        "rmse": round(rmse,2),
        "mae": round(mae,2),
        "formula": "Accuracy = (1 - RMSE / Mean Actual) * 100"
    })

if __name__ == "__main__":
    app.run(debug=True)