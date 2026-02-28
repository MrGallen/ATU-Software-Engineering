import pandas as pd

# Load your data
df = pd.read_csv('forest_data.csv')

# 1. Calculate Sound Risk (0.0 to 1.0)
# We divide by 255 because that is the max volume.
df['Sound_Risk'] = df['Sound(0-255)'] / 255

# 2. Calculate Shake Risk (0.0 to 1.0)
# We just add the absolute X and Y tilt. 
# We divide by 1000 to keep the number roughly between 0 and 1.
df['Shake_Risk'] = (df['Accel_X'].abs() + df['Accel_Y'].abs()) / 1023

# 3. Final Storm Score (Average of both)
df['Storm_Score'] = (df['Sound_Risk'] + df['Shake_Risk']) / 2

# 4. Create a Text Warning
def get_alert(score):
    if score > 0.5:
        return "STORM WARNING"
    return "Safe"

# Apply the warning to every row
df['Alert'] = df['Storm_Score'].apply(get_alert)

# --- ADAPTIVE STORM SYSTEM ---

# 1. Define the Window (Short Term Memory)
# unlike Fire (which changes slowly), Sound/Shake changes fast.
# We want a short memory, e.g., the last 10-20 readings.
window = 10

# 2. Calculate the Baseline (Background Noise/Vibration)
# This learns what "Normal" sounds/feels like right now.
df['Background_Level'] = df['Storm_Score'].rolling(window=window).mean()

# 3. Calculate Volatility (Standard Deviation)
# This sees how "jumpy" the data usually is.
df['Variability'] = df['Storm_Score'].rolling(window=window).std()

# 4. Set the Dynamic Threshold
# We use 3x Standard Deviation here.
# Why? Because sound has lots of random spikes. We only want REAL outliers.
df['Adaptive_Threshold'] = df['Background_Level'] + (3 * df['Variability'])

# 5. The Adaptive Alert Function
def get_adaptive_storm_alert(row):
    # Wait for the model to learn (skip first 20 rows)
    if pd.isna(row['Adaptive_Threshold']):
        return "Calibrating..."
    
    current_score = row['Storm_Score']
    threshold = row['Adaptive_Threshold']
    
    # TRIGGER: Only alert if we spike WAY above the current background noise
    if current_score > threshold:
        # Sanity Check: Ignore tiny whispers even if they are "above average"
        if current_score > 0.2: 
            return "STORM DETECTED ⛈️"
            
    return "Stable"

# Apply the adaptive logic
df['Adaptive_Storm_Alert'] = df.apply(get_adaptive_storm_alert, axis=1)

# --- VIEW RESULTS ---
# See how the threshold moves up and down with the noise
print(df[['Storm_Score', 'Background_Level', 'Adaptive_Threshold', 'Adaptive_Storm_Alert']].tail(50))

# 2. Calculate Individual Risk Factors (scaled 0-100)

# Temperature Risk: We assume 40°C is maximum danger.
# Logic: (Current Temp / 40) * 100
df['Temp_Risk'] = (df['Temp(C)'] / 40) * 100

# Humidity Risk: Low humidity is dangerous.
# Logic: 100 - Current Humidity
df['Humid_Risk'] = 100 - df['Humidity(%)']

# Soil Moisture Risk: Low moisture is dangerous.
# Logic: We assume max moisture is 1023. We invert it so lower = higher risk.
df['Soil_Risk'] = ((1023 - df['SoilMoisture']) / 1023) * 100

# 3. Calculate Final Probability (Average of the three)
df['Wildfire_Chance_0_100'] = (df['Temp_Risk'] + df['Humid_Risk'] + df['Soil_Risk']) / 3

# 4. Clean up the data (Clip to 0-100 range and round)
df['Wildfire_Chance_0_100'] = df['Wildfire_Chance_0_100'].clip(0, 100).round(1)

# 5. Add a Text Alert
def get_fire_alert(prob):
    if prob > 75:
        return "EXTREME DANGER"
    elif prob > 50:
        return "High Risk"
    else:
        return "Safe"

df['Alert_Wildfire'] = df['Wildfire_Chance_0_100'].apply(get_fire_alert)

# --- SIMULATION TEST ---
# Let's force a sudden spike in the data to test the adaptation
# We act like a "Flash Drought" hit on Day 8 and 9

# Create a dummy dataframe to test logic
#df = pd.DataFrame({    'Wildfire_Chance_0_100': [10, 10, 10, 10, 10, 10, 10, 80, 85, 10] })

# Apply your logic#
df['Baseline'] = df['Wildfire_Chance_0_100'].rolling(window=5).mean()
df['Std_Dev'] = df['Wildfire_Chance_0_100'].rolling(window=5).std()
df['Threshold'] = df['Baseline'] + (2 * df['Std_Dev'])

def check_alert(row):
    if row['Wildfire_Chance_0_100'] > row['Threshold'] and row['Wildfire_Chance_0_100'] > 20:
        return "⚠️ ADAPTIVE ALERT"
    return "Stable"

df['Status'] = df.apply(check_alert, axis=1)
print(df.tail(50))


# 4. Clean up the data (Clip to 0-100 range and round)
df['Wildfire_Chance_0_100'] = df['Wildfire_Chance_0_100'].clip(0, 100).round(1)

# 5. Add a Text Alert
def get_fire_alert(prob):
    if prob > 75:
        return "EXTREME DANGER"
    elif prob > 50:
        return "High Risk"
    else:
        return "Safe"

df['Alert_Wildfire'] = df['Wildfire_Chance_0_100'].apply(get_fire_alert)
print(df)

# --- PART 1: ANALYZE THE MOST RECENT DATA ---
# We grab ONLY the last 10 readings (The "Learning Batch")
last_10_readings = df.tail(10)

print("--- ANALYZING RECENT CONDITIONS (Last 10 readings) ---")
recent_avg_risk = last_10_readings['Wildfire_Chance_0_100'].mean()
recent_volatility = last_10_readings['Wildfire_Chance_0_100'].std()

print(f"Recent Average Risk: {recent_avg_risk:.1f}%")
print(f"Recent Volatility:   {recent_volatility:.1f}")

# --- PART 2: UPDATE THE MODEL FOR THE FUTURE ---
# We define the NEW formula based on this recent data.
# This variable 'future_threshold' is what the system will use starting NOW.

future_threshold = recent_avg_risk + (2 * recent_volatility)

# Sanity Check: Ensure the threshold doesn't get too dangerous
# Even if it's been super hot lately, we can't let the danger limit go above 90%
if future_threshold > 90:
    future_threshold = 90

print("\n--- SYSTEM UPDATED ---")
print(f"Old Threshold: 50.0% (Static)")
print(f"New 'Adaptive' Threshold for future data: {future_threshold:.1f}%")

# --- PART 3: SIMULATE THE FUTURE ---
# Let's say a new reading comes in tomorrow...
new_reading = 65.0 

print(f"\n--- NEW READING RECEIVED: {new_reading}% ---")

# The OLD model would say:
if new_reading > 50:
    print("Old Model says: 🚨 DANGER (Because > 50)")

# The NEW (Updated) model says:
if new_reading > future_threshold:
    print(f"New Model says: 🚨 DANGER (Because > {future_threshold:.1f})")
else:
    print(f"New Model says: ✅ SAFE (Because {new_reading} is within the new normal range)")

# Simple Model: Invert the light reading
# 1. Convert Light (0-255) to Percentage (0-100) -> df['Light(0-255)'] / 2.55
# 2. Subtract from 100 to get "Shade Percentage"
df['Canopy_Density'] = 100 - (df['Light(0-255)'] / 2.55)

# Round to 1 decimal place
df['Canopy_Density'] = df['Canopy_Density'].round(1)

# --- ADAPTIVE CANOPY MODEL ---

# 1. Determine "Local Max Light" (Short term memory)
# We look at the last 24 hours (assuming 1 reading per hour) to find the brightest moment.
# This helps the model adapt to cloudy days vs sunny days.
window_size = 5 
df['Recent_Max_Light'] = df['Light(0-255)'].rolling(window=window_size).max()

# 2. Adaptive Calculation
def calculate_adaptive_density(row):
    current_light = row['Light(0-255)']
    local_max = row['Recent_Max_Light']
    
    # Avoid division by zero if it's pitch black everywhere
    if local_max < 10: 
        return 100.0 # Assume night time = full coverage assumption or ignore
        
    # ADAPTATION: We scale density based on the RECENT max, not absolute 255.
    # If the brightest it gets today is only 150 (cloudy), then 150 becomes our "0% Density" reference.
    adaptive_pct = (current_light / local_max) * 100
    density = 100 - adaptive_pct
    
    return round(density, 1)

df['Adaptive_Density'] = df.apply(calculate_adaptive_density, axis=1)

# Compare:
# On a cloudy day (Max light 150), standard model says "40% Density" (Wrong).
# Adaptive model says "0% Density" (Correct - it knows 150 is the max brightness today).
print(df[['Light(0-255)', 'Recent_Max_Light', 'Canopy_Density', 'Adaptive_Density']].tail(50))