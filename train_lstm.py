import pandas as pd
import numpy as np
import joblib

from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense

# Load dataset
data = pd.read_csv("ganapathy_daily_water_real_street_scale.csv")

# Convert Date column (IMPORTANT FIX)
data['Date'] = pd.to_datetime(data['Date'], dayfirst=True)

# Sort by date
data = data.sort_values('Date')

# Use water usage as time series
water = data[['Daily_Water_Used_Liters']].values

# Scale data
scaler = MinMaxScaler()
water_scaled = scaler.fit_transform(water)

# Save scaler
joblib.dump(scaler, "scaler.pkl")

# Create sequences (30-day window)
window = 30

X = []
y = []

for i in range(len(water_scaled) - window):
    X.append(water_scaled[i:i+window])
    y.append(water_scaled[i+window])

X = np.array(X)
y = np.array(y)

# Build LSTM model
model = Sequential()
model.add(LSTM(64, input_shape=(window, 1)))
model.add(Dense(1))

model.compile(optimizer='adam', loss='mse')

# Train model
model.fit(X, y, epochs=50, batch_size=16)

# Save model
model.save("lstm_model.h5")

print("Model trained successfully")
