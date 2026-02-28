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

print(df)

import mb_detect
import serial

# Returns the port name as a string (e.g., "COM3")
port = mb_detect.find()
print(port)

if port:
    print(f"Connected to {port}") 
    # Example output: Connected to COM3
    
    # You can pass the variable directly to pyserial
    ser = serial.Serial(port, 115200)
else:
    print("No micro:bit found.")
    
def check_tree_risk(x, y, sound):
    sound_risk = sound/255
    shake = (abs(x) + abs(y)) /1023
    risk = (sound_risk + shake) / 2
    if risk > .5:
        word = 'STORM WARNING'
    else:
        word = 'Safe'
    return risk, word

print("--- SCENARIO B: THE LOUD BIRD TEST ---")
print("Simulating MAX sound, but ZERO movement...")

# Case 1: Pure Silence, No Movement
r1, s1 = check_tree_risk(0, 0, 0)
print(f"1. Silence + Still:   Score {r1:.2f} -> {s1}")

# Case 2: Max Sound, No Movement
# Sound = 255, X=0, Y=0
r2, s2 = check_tree_risk(0, 0, 255)
print(f"2. Scream + Still:    Score {r2:.2f} -> {s2}")

# Case 3: Max Sound, Slight Breeze
# Sound = 255, X=50, Y=50
r3, s3 = check_tree_risk(50, 50, 255)
print(f"3. Scream + Breeze:   Score {r3:.2f} -> {s3}")

print("\n--- SIMULATION 2: Chainsaw Test (False Alarm Check) ---")
print("We keep the tree still (X=0) but max out the sound.")

# Keep X and Y at 0 (No wind)
fake_x = 50
fake_y = 50

# Loop Sound from 100 to 255
for fake_sound in range(40, 260, 50):
    score, alert = check_tree_risk(fake_x, fake_y, fake_sound)
    print(f"Quiet Tree, Sound={fake_sound} -> Risk: {score:.2f} ({alert})")
    
print("--- SCENARIO A: APPROACHING STORM ---")
print("Simulating wind speed increasing from 0% to 100%...")
import time
for intensity in range(0, 110, 10):
        # Simulate values increasing together
    # Max X/Y is usually ~1023. Max Sound is 255.
    
    sim_x = int(1023 * (intensity / 100))
    sim_y = int(1023 * (intensity / 100))
    sim_sound = int(255 * (intensity / 100))
    
    # Run the check
    risk_score, status = check_tree_risk(sim_x, sim_y, sim_sound)
    
    # Print bar chart for visual effect
    bar = "|" * int(risk_score * 10) 
    print(f"Intensity {intensity}% | Score: {risk_score:.2f} {bar} -> {status}")
    time.sleep(0.1)
    
    
try:
    print('Live Data')
    while True:
        line = ser.readline().decode('utf-8').strip()
        #print(line)
        data = line.split(':')
        #print(data)
        x = int(data[1])
        y = int(data[3])
        sound = int(data[5])
        print(f'Movement - {x,y} Sound - {sound}')
        risk, defined = check_tree_risk(x, y, sound)
        print(f'Risk - {risk}')
        print(f'{defined}')
    
except KeyboardInterrupt:
    print("\n\nExiting program.")
except Exception as e:
    print(f"An error occurred during communication: {e}")
finally:
    # Always close the serial port
    if 'ser' in locals() and ser.is_open:
        ser.close()
        print("Serial connection closed.")





'''
# --- SCENARIO 1: SUPER-TYPHOON ---
# "What if Sound and Shaking both hit extreme levels?"

# 1. Create a copy of the data
df_typhoon = df.copy()

# 2. Simulate the Disaster
# Set Sound to Max (255)
df_typhoon['Sound(0-255)'] = 255
# Set Shaking to High (e.g., 800 on X and Y)
df_typhoon['Accel_X'] = 800
df_typhoon['Accel_Y'] = 800

# 3. Re-run the Storm Logic
df_typhoon['Sound_Risk'] = df_typhoon['Sound(0-255)'] / 255
df_typhoon['Shake_Risk'] = (df_typhoon['Accel_X'].abs() + df_typhoon['Accel_Y'].abs()) / 1023
df_typhoon['Storm_Score'] = (df_typhoon['Sound_Risk'] + df_typhoon['Shake_Risk']) / 2
df_typhoon['Alert'] = df_typhoon['Storm_Score'].apply(get_alert)

# 4. Check the Results
print("--- SCENARIO 1 RESULTS ---")
print(f"Average Storm Score: {df_typhoon['Storm_Score'].mean():.2f}")
print("Number of Warnings:", df_typhoon[df_typhoon['Alert'] == "STORM WARNING"].shape[0])
print(df_typhoon[['Sound_Risk', 'Shake_Risk', 'Storm_Score', 'Alert']].head(2))

# --- SCENARIO 2: FALSE ALARM CHECK ---
# "What if it's loud, but the tree isn't moving?"

# 1. Create a copy
df_noise = df.copy()

# 2. Simulate the Condition
# Loud Noise (Thunder/Plane)
df_noise['Sound(0-255)'] = 250
# But NO movement (Perfectly still)
df_noise['Accel_X'] = 0
df_noise['Accel_Y'] = 0

# 3. Re-run the Storm Logic
df_noise['Sound_Risk'] = df_noise['Sound(0-255)'] / 255
df_noise['Shake_Risk'] = (df_noise['Accel_X'].abs() + df_noise['Accel_Y'].abs()) / 1023
df_noise['Storm_Score'] = (df_noise['Sound_Risk'] + df_noise['Shake_Risk']) / 2
df_noise['Alert'] = df_noise['Storm_Score'].apply(get_alert)

# 4. Check the Results
print("\n--- SCENARIO 2 RESULTS ---")
# The score should be around 0.49 (Just below the 0.5 threshold)
print(f"Average Storm Score: {df_noise['Storm_Score'].mean():.2f}")
print("Number of Warnings:", df_noise[df_noise['Alert'] == "STORM WARNING"].shape[0])
print(df_noise[['Sound_Risk', 'Shake_Risk', 'Storm_Score', 'Alert']].head(2))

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

print(df)


# --- SCENARIO 1: HEATWAVE (Global Warming) ---
# "What if the forest is 10 degrees hotter?"

# 1. Create a separate copy of the data
df_heatwave = df.copy()

# 2. Modify the Variable: Add 10°C to every reading
df_heatwave['Temp(C)'] = df_heatwave['Temp(C)'] + 10

# 3. Re-run the Wildfire Logic with the NEW temperature
df_heatwave['Temp_Risk'] = (df_heatwave['Temp(C)'] / 40) * 100
# (Humidity and Soil stay the same, so we re-use the old columns)
df_heatwave['Wildfire_Chance_0_100'] = (df_heatwave['Temp_Risk'] + df['Humid_Risk'] + df['Soil_Risk']) / 3

# 4. Clean up
df_heatwave['Wildfire_Chance_0_100'] = df_heatwave['Wildfire_Chance_0_100'].clip(0, 100).round(1)
df_heatwave['Alert_Wildfire'] = df_heatwave['Wildfire_Chance_0_100'].apply(get_fire_alert)

# 5. Observe the Change
print("--- SCENARIO 1 RESULTS (Heatwave) ---")
print(f"Original Average Risk: {df['Wildfire_Chance_0_100'].mean():.1f}%")
print(f"Heatwave Average Risk: {df_heatwave['Wildfire_Chance_0_100'].mean():.1f}%")

# Count how many "EXTREME DANGER" alerts happened in the new scenario
new_alerts = df_heatwave[df_heatwave['Alert_Wildfire'] == "EXTREME DANGER"].shape[0]
print(f"Number of Extreme Alerts Triggered: {new_alerts}")

# --- SCENARIO 2: FLASH DROUGHT (Compound Risk) ---
# "What if it gets hotter AND the soil dries out?"

# 1. Create a separate copy
df_drought = df.copy()

# 2. Modify TWO Variables
df_drought['Temp(C)'] = df_drought['Temp(C)'] + 5         # It gets hotter
df_drought['SoilMoisture'] = df_drought['SoilMoisture'] - 300  # It gets much drier

# Fix negative numbers (Moisture can't go below 0)
df_drought['SoilMoisture'] = df_drought['SoilMoisture'].clip(lower=0)

# 3. Re-run the Wildfire Logic with NEW Temp and NEW Soil
df_drought['Temp_Risk'] = (df_drought['Temp(C)'] / 40) * 100
df_drought['Soil_Risk'] = ((1023 - df_drought['SoilMoisture']) / 1023) * 100

# Recalculate Final Score
df_drought['Wildfire_Chance_0_100'] = (df_drought['Temp_Risk'] + df['Humid_Risk'] + df_drought['Soil_Risk']) / 3
df_drought['Wildfire_Chance_0_100'] = df_drought['Wildfire_Chance_0_100'].clip(0, 100).round(1)

# 4. Observe the Change
print("\n--- SCENARIO 2 RESULTS (Flash Drought) ---")
# Compare a specific moment (e.g., Row 50) to see the massive jump
row = 50
print(f"Original Risk at Row {row}: {df['Wildfire_Chance_0_100'].iloc[row]}%")
print(f"Drought Risk at Row {row}:  {df_drought['Wildfire_Chance_0_100'].iloc[row]}%")

# 2. Define the Prediction Logic
def predict_weather(row):
    temp = row['Temp(C)']
    humid = row['Humidity(%)']
    
        # Rule 1: High Humidity (>70%) usually means precipitation or clouds
    if humid > 70:
        if temp > 20:
            return "Stormy / Rain"
        else:
            return "Cloudy / Fog"
        
        # Rule 2: Moderate Humidity (40-70%)
    elif humid > 40:
        if temp > 20:
            return "Partly Cloudy"
        else:
            return "Cool & Overcast"
        
        # Rule 3: Low Humidity (<40%) usually means clear skies
    else:
        if temp > 25:
            return "Sunny / Hot"
        else:
            return "Clear & Cold"
    

# 3. Apply the prediction to every row
df['Weather_Forecast'] = df.apply(predict_weather, axis=1)

# --- SCENARIO 1: TROPICAL MONSOON ---
# "What if it gets hotter (+5C) AND wetter (+20% Humidity)?"

# 1. Create a copy
df_monsoon = df.copy()

# 2. Modify Variables
df_monsoon['Temp(C)'] = df_monsoon['Temp(C)'] + 5
df_monsoon['Humidity(%)'] = df_monsoon['Humidity(%)'] + 20

# Clip humidity so it doesn't go over 100%
df_monsoon['Humidity(%)'] = df_monsoon['Humidity(%)'].clip(upper=100)

# 3. Re-run Prediction Logic
df_monsoon['Weather_Forecast'] = df_monsoon.apply(predict_weather, axis=1)

# 4. Compare Results
print("--- SCENARIO 1 RESULTS (Monsoon) ---")
# Count how many days are now predicted as "Stormy / Rain"
original_storms = df[df['Weather_Forecast'] == "Stormy / Rain"].shape[0]
new_storms = df_monsoon[df_monsoon['Weather_Forecast'] == "Stormy / Rain"].shape[0]

print(f"Original Stormy Days: {original_storms}")
print(f"Monsoon Stormy Days:  {new_storms}")
# You should see a huge increase in storm predictions.

# --- SCENARIO 2: ARCTIC FREEZE ---
# "What if a cold front hits and drops temps by 15 degrees?"

# 1. Create a copy
df_arctic = df.copy()

# 2. Modify Variable
df_arctic['Temp(C)'] = df_arctic['Temp(C)'] - 15

# 3. Re-run Prediction Logic
df_arctic['Weather_Forecast'] = df_arctic.apply(predict_weather, axis=1)

# 4. Compare Results
print("\n--- SCENARIO 2 RESULTS (Arctic Freeze) ---")
# Check a specific row where it used to be "Sunny/Hot"
# (Assuming Row 0 or similar was warm in your data)
print(f"Original Forecast (Row 0): {df['Weather_Forecast'].iloc[0]}")
print(f"Arctic Forecast (Row 0):   {df_arctic['Weather_Forecast'].iloc[0]}")

# Count how many "Clear & Cold" days we have now
cold_days = df_arctic[df_arctic['Weather_Forecast'] == "Clear & Cold"].shape[0]
print(f"Total Cold Days predicted: {cold_days}")


# 1. SETUP: Forest Constants
NUM_TREES = 50
MAX_CO2_PER_TREE = 25  # kg per year
MAX_FOREST_CAPACITY = NUM_TREES * MAX_CO2_PER_TREE  # 1250 kg total

# --- PART A: ORIGINAL SCENARIO ---
# Calculate Original Efficiency
df['Efficiency'] = (df['SoilMoisture'] / 10) - df['Temp(C)']
df['Efficiency'] = df['Efficiency'].clip(0, 100)

# Calculate Original CO2 Absorbed
# Formula: Max Capacity * (Efficiency / 100)
df['CO2_Absorbed_kg'] = MAX_FOREST_CAPACITY * (df['Efficiency'] / 100)
original_total = df['CO2_Absorbed_kg'].sum()

# --- PART B: WARMING SCENARIO (+10°C) ---
df_warming = df.copy()

# Increase Temp by 10 degrees
df_warming['Temp(C)'] = df_warming['Temp(C)'] + 10

# Calculate New Efficiency
df_warming['Efficiency'] = (df_warming['SoilMoisture'] / 10) - df_warming['Temp(C)']
df_warming['Efficiency'] = df_warming['Efficiency'].clip(0, 100)

# Calculate New CO2 Absorbed
df_warming['CO2_Absorbed_kg'] = MAX_FOREST_CAPACITY * (df_warming['Efficiency'] / 100)
warming_total = df_warming['CO2_Absorbed_kg'].sum()

# --- PART C: THE COMPARISON ---
print("--- CO2 ABSORPTION REPORT ---")
# Note: We divide by len(df) to get the "Average Annual Rate" based on this data snapshot
avg_original = df['CO2_Absorbed_kg'].mean()
avg_warming = df_warming['CO2_Absorbed_kg'].mean()

print(f"Normal Conditions Absorption: {avg_original:.2f} kg")
print(f"Global Warming (+10C) Absorption: {avg_warming:.2f} kg")

loss = avg_original - avg_warming
print(f"LOSS due to Heat: {loss:.2f} kg per timestamp")
print(f"Percentage Lost: {(loss / avg_original) * 100:.1f}%")

# Check a specific row (e.g., Row 50)
print(f"Row 50 Change: {df['Efficiency'].iloc[50]:.1f}% -> {df_warming['Efficiency'].iloc[50]:.1f}%")

# 1. Calculate how much "Spare Water" we have above the danger zone (200)
df['Spare_Water'] = df['SoilMoisture'] - 200

# 2. Predict Survival Time
# We divide spare water by temperature (assuming Hotter = Faster Drying)
df['Hours_To_Wilt'] = df['Spare_Water'] / df['Temp(C)']

# Clean up negative numbers (meaning it's already dead)
df['Hours_To_Wilt'] = df['Hours_To_Wilt'].clip(lower=0).round(1)

# --- SCENARIO 1: HEAT DOME (Double Temperature) ---
# "What if the heat makes the water evaporate twice as fast?"

# 1. Create a copy
df_heat = df.copy()

# 2. Modify Variable: Double the temperature
df_heat['Temp(C)'] = df_heat['Temp(C)'] * 2

# 3. Re-run Survival Logic
df_heat['Spare_Water'] = df_heat['SoilMoisture'] - 200
df_heat['Hours_To_Wilt'] = df_heat['Spare_Water'] / df_heat['Temp(C)']
df_heat['Hours_To_Wilt'] = df_heat['Hours_To_Wilt'].clip(lower=0).round(1)

# 4. Compare Results
print("--- SCENARIO 1 RESULTS (Heat Dome) ---")
# Compare the average survival time
print(f"Original Avg Survival Time: {df['Hours_To_Wilt'].mean():.1f} hours")
print(f"Heat Dome Avg Survival Time: {df_heat['Hours_To_Wilt'].mean():.1f} hours")

# Check a specific row (e.g., Row 0)
print(f"Row 0 Survival: {df['Hours_To_Wilt'].iloc[0]} hrs -> {df_heat['Hours_To_Wilt'].iloc[0]} hrs")

# --- SCENARIO 2: CRITICAL WATER LOSS ---
# "What if the soil is already drying out?"

# 1. Create a copy
df_dry = df.copy()

# 2. Modify Variable: Reduce moisture by 300
df_dry['SoilMoisture'] = df_dry['SoilMoisture'] - 300

# 3. Re-run Survival Logic
df_dry['Spare_Water'] = df_dry['SoilMoisture'] - 200
df_dry['Hours_To_Wilt'] = df_dry['Spare_Water'] / df_dry['Temp(C)']
df_dry['Hours_To_Wilt'] = df_dry['Hours_To_Wilt'].clip(lower=0).round(1)

# 4. Compare Results
print("\n--- SCENARIO 2 RESULTS (Water Loss) ---")
# Count how many trees are already dead (0 hours left)
dead_original = df[df['Hours_To_Wilt'] == 0].shape[0]
dead_dry = df_dry[df_dry['Hours_To_Wilt'] == 0].shape[0]

print(f"Trees dead originally: {dead_original}")
print(f"Trees dead in dry scenario: {dead_dry}")

# Calculate the drop in average survival time
print(f"Avg Survival Time: {df['Hours_To_Wilt'].mean():.1f} -> {df_dry['Hours_To_Wilt'].mean():.1f} hours")

# Simple Model: Add Temp and Humidity
# A score over 100 usually means it's warm and muggy enough for mold.
df['Fungus_Risk_Score'] = df['Temp(C)'] + df['Humidity(%)']

def check_fungus(score):
    if score > 100:
        return "HIGH RISK (Mold/Rot)"
    else:
        return "Low Risk"

df['Fungus_Warning'] = df['Fungus_Risk_Score'].apply(check_fungus)

# --- SCENARIO 1: RAINFOREST (High Humidity) ---
# "What if it becomes constantly wet?"

# 1. Create a copy
df_rainforest = df.copy()

# 2. Modify Variable: Force Humidity to 90%
df_rainforest['Humidity(%)'] = 90

# 3. Re-run Fungus Logic
df_rainforest['Fungus_Risk_Score'] = df_rainforest['Temp(C)'] + df_rainforest['Humidity(%)']
df_rainforest['Fungus_Warning'] = df_rainforest['Fungus_Risk_Score'].apply(check_fungus)

# 4. Compare Results
print("--- SCENARIO 1 RESULTS (Rainforest) ---")
# Count the increase in warnings
original_risks = df[df['Fungus_Warning'] == "HIGH RISK (Mold/Rot)"].shape[0]
rainforest_risks = df_rainforest[df_rainforest['Fungus_Warning'] == "HIGH RISK (Mold/Rot)"].shape[0]

print(f"Original Mold Risks: {original_risks}")
print(f"Rainforest Mold Risks: {rainforest_risks}")

# Check the average score
print(f"Avg Risk Score: {df['Fungus_Risk_Score'].mean():.1f} -> {df_rainforest['Fungus_Risk_Score'].mean():.1f}")

# --- SCENARIO 2: DESERT (Dry Heat) ---
# "What if it's hot but very dry?"

# 1. Create a copy
df_desert = df.copy()

# 2. Modify Variables: Hot Temp, Low Humidity
df_desert['Temp(C)'] = 40
df_desert['Humidity(%)'] = 10

# 3. Re-run Fungus Logic
df_desert['Fungus_Risk_Score'] = df_desert['Temp(C)'] + df_desert['Humidity(%)']
df_desert['Fungus_Warning'] = df_desert['Fungus_Risk_Score'].apply(check_fungus)

# 4. Compare Results
print("\n--- SCENARIO 2 RESULTS (Desert) ---")
# Count how many warnings exist (Should be ZERO)
desert_risks = df_desert[df_desert['Fungus_Warning'] == "HIGH RISK (Mold/Rot)"].shape[0]

print(f"Desert Mold Risks: {desert_risks}")
# The score should be exactly 50 everywhere
print(f"Avg Risk Score: {df_desert['Fungus_Risk_Score'].mean():.1f}")

# Simple Model: Calculate how much water the soil is "rejecting"
# We assume 700 is the "saturation point" (sponge is full)
df['Flood_Runoff'] = df['SoilMoisture'] - 700

# If the result is negative, make it 0 (the soil can still drink more)
df['Flood_Runoff'] = df['Flood_Runoff'].clip(lower=0)

# Show a generic alert
def get_flood_alert(runoff):
    if runoff > 0:
        return "FLOOD RISK: Ground Saturated"
    return "Safe: Soil can absorb rain"

df['Flood_Alert'] = df['Flood_Runoff'].apply(get_flood_alert)

# --- SCENARIO 1: URBANIZATION (Paving the Forest) ---
# "What if the ground can't hold water anymore?"

# 1. Create a copy
df_concrete = df.copy()

# 2. Modify Logic: Lower the limit from 700 to 100
# Concrete fills up instantly!
df_concrete['Flood_Runoff'] = df_concrete['SoilMoisture'] - 100

# Clip negative numbers
df_concrete['Flood_Runoff'] = df_concrete['Flood_Runoff'].clip(lower=0)
df_concrete['Flood_Alert'] = df_concrete['Flood_Runoff'].apply(get_flood_alert)

# 3. Compare Results
print("--- SCENARIO 1 RESULTS (Urbanization) ---")
# Count flood warnings in the original forest vs the concrete city
forest_floods = df[df['Flood_Alert'].str.contains("FLOOD")].shape[0]
city_floods = df_concrete[df_concrete['Flood_Alert'].str.contains("FLOOD")].shape[0]

print(f"Floods in Forest: {forest_floods}")
print(f"Floods in City:   {city_floods}")

# --- SCENARIO 2: FLASH FLOOD (Sudden Rain) ---
# "What if heavy rain hits instantly?"

# 1. Create a copy
df_storm = df.copy()

# 2. Modify Variable: Add massive moisture (simulating rain)
df_storm['SoilMoisture'] = df_storm['SoilMoisture'] + 300
# Cap it at max sensor value (1023)
df_storm['SoilMoisture'] = df_storm['SoilMoisture'].clip(upper=1023)

# 3. Re-run Flood Logic
df_storm['Flood_Runoff'] = df_storm['SoilMoisture'] - 700
df_storm['Flood_Runoff'] = df_storm['Flood_Runoff'].clip(lower=0)

# 4. Compare Results
print("\n--- SCENARIO 2 RESULTS (Flash Flood) ---")
# Compare the severity of the runoff (how much water is overflowing)
avg_runoff_normal = df['Flood_Runoff'].mean()
avg_runoff_storm = df_storm['Flood_Runoff'].mean()

print(f"Normal Runoff Volume: {avg_runoff_normal:.1f}")
print(f"Storm Runoff Volume:  {avg_runoff_storm:.1f}")

# Simple Model: Invert the light reading
# 1. Convert Light (0-255) to Percentage (0-100) -> df['Light(0-255)'] / 2.55
# 2. Subtract from 100 to get "Shade Percentage"
df['Canopy_Density'] = 100 - (df['Light(0-255)'] / 2.55)

# Round to 1 decimal place
df['Canopy_Density'] = df['Canopy_Density'].round(1)

# --- SCENARIO 1: ILLEGAL LOGGING (Deforestation) ---
# "What if the trees are cut down?"

# 1. Create a copy
df_logged = df.copy()

# 2. Modify Variable: Max sunlight everywhere
df_logged['Light(0-255)'] = 255

# 3. Re-run Canopy Logic
df_logged['Canopy_Density'] = 100 - (df_logged['Light(0-255)'] / 2.55)
df_logged['Canopy_Density'] = df_logged['Canopy_Density'].round(1)

# 4. Compare Results
print("--- SCENARIO 1 RESULTS (Logging) ---")
# Compare the density before and after
avg_density_normal = df['Canopy_Density'].mean()
avg_density_logged = df_logged['Canopy_Density'].mean()

print(f"Original Density: {avg_density_normal:.1f}%")
print(f"Logged Density:   {avg_density_logged:.1f}%")
# Result should be 0.0%

# --- SCENARIO 2: AFFORESTATION (Regrowth) ---
# "What if we plant a very dense forest?"

# 1. Create a copy
df_dense = df.copy()

# 2. Modify Variable: Very low light (deep shade)
df_dense['Light(0-255)'] = 20

# 3. Re-run Canopy Logic
df_dense['Canopy_Density'] = 100 - (df_dense['Light(0-255)'] / 2.55)
df_dense['Canopy_Density'] = df_dense['Canopy_Density'].round(1)

# 4. Compare Results
print("\n--- SCENARIO 2 RESULTS (Afforestation) ---")
avg_density_dense = df_dense['Canopy_Density'].mean()

print(f"Original Density: {avg_density_normal:.1f}%")
print(f"New Dense Forest: {avg_density_dense:.1f}%")
# Result should be around 92%

# Simple Model: Multiply Light by Temperature
# Higher number = Higher stress on the leaves
df['Scorch_Index'] = df['Light(0-255)'] * df['Temp(C)']

def check_scorch(index):
    if index > 5000:
        return "WARNING: Leaf Scorch Risk"
    return "Safe"

df['Scorch_Alert'] = df['Scorch_Index'].apply(check_scorch)

# --- SCENARIO 1: DEFORESTATION (Full Sun Exposure) ---
# "What if the protective canopy is removed?"

# 1. Create a copy
df_exposed = df.copy()

# 2. Modify Variable: Max Light (Direct Sun)
df_exposed['Light(0-255)'] = 255

# 3. Re-run Scorch Logic
df_exposed['Scorch_Index'] = df_exposed['Light(0-255)'] * df_exposed['Temp(C)']
df_exposed['Scorch_Alert'] = df_exposed['Scorch_Index'].apply(check_scorch)

# 4. Compare Results (The Impact)
print("--- SCENARIO 1 RESULTS (Clear-Cutting) ---")
# Count how many timestamps are now dangerous
original_burns = df[df['Scorch_Alert'] == "WARNING: Leaf Scorch Risk"].shape[0]
new_burns = df_exposed[df_exposed['Scorch_Alert'] == "WARNING: Leaf Scorch Risk"].shape[0]

print(f"Original Dangerous Moments: {original_burns}")
print(f"Deforested Dangerous Moments: {new_burns}")

# Calculate percentage of time plants are burning
percent_burned = (new_burns / len(df)) * 100
print(f"Impact: Plants are burning {percent_burned:.1f}% of the time.")

# --- SCENARIO 2: HEAT STRESS (Rising Temps) ---
# "What if it gets hotter, even with shade?"

# 1. Create a copy
df_hot = df.copy()

# 2. Modify Variable: Increase Temp by 10C
df_hot['Temp(C)'] = df_hot['Temp(C)'] + 10

# 3. Re-run Scorch Logic
df_hot['Scorch_Index'] = df_hot['Light(0-255)'] * df_hot['Temp(C)']
df_hot['Scorch_Alert'] = df_hot['Scorch_Index'].apply(check_scorch)

# 4. Compare Results
print("\n--- SCENARIO 2 RESULTS (Climate Stress) ---")
avg_stress_normal = df['Scorch_Index'].mean()
avg_stress_hot = df_hot['Scorch_Index'].mean()

print(f"Normal Stress Level: {avg_stress_normal:.0f}")
print(f"Heatwave Stress Level: {avg_stress_hot:.0f}")

# Check if we crossed the 5000 danger line on average
if avg_stress_hot > 5000:
    print("CRITICAL: The entire forest is at risk.")
else:
    print("Status: Stressed, but surviving.")

print(df)

# Save the main dataframe to a new CSV file
df.to_csv('forest_risk_results.csv', index=False)

print("Success! Saved results to 'forest_risk_results.csv'")

# --- SCENARIO 1: HEATWAVE SIMULATION ---
# "What if the temperature is 5 degrees hotter?"

# Create a copy of the data so we don't mess up the original
df_scenario = df.copy()

# Apply the change
df_scenario['Temp(C)'] = df_scenario['Temp(C)'] + 5

# Re-run the Wildfire Logic
df_scenario['Temp_Risk'] = (df_scenario['Temp(C)'] / 40) * 100
df_scenario['Wildfire_Chance'] = (df_scenario['Temp_Risk'] + df['Humid_Risk'] + df['Soil_Risk']) / 3

# Compare the Average Risk
print("Original Average Wildfire Risk:", df['Wildfire_Chance_0_100'].mean())
print("Heatwave Scenario Risk:", df_scenario['Wildfire_Chance'].mean())


# --- SCENARIO 2: DEFORESTATION SIMULATION ---
# "What if the canopy is removed?"

df_deforest = df.copy()

# Simulate trees being cut: Light levels skyrocket to 200+ everywhere
df_deforest['Light(0-255)'] = 220 

# Re-run Scorch Model
df_deforest['Scorch_Index'] = df_deforest['Light(0-255)'] * df_deforest['Temp(C)']
df_deforest['Scorch_Alert'] = df_deforest['Scorch_Index'].apply(check_scorch)

# Count how many warnings we get now
print("Original Scorch Warnings:", df[df['Scorch_Alert'] == "WARNING: Leaf Scorch Risk"].shape[0])
print("Deforested Scorch Warnings:", df_deforest[df_deforest['Scorch_Alert'] == "WARNING: Leaf Scorch Risk"].shape[0])

# --- SCENARIO 3: HURRICANE SIMULATION ---
# "What if wind and rain hit max levels?"

df_storm = df.copy()

# Max out the sensors
df_storm['Sound(0-255)'] = 255  # Deafening noise
df_storm['Accel_X'] = 1000      # Violent shaking

# Re-run Storm Model
df_storm['Sound_Risk'] = df_storm['Sound(0-255)'] / 255
df_storm['Shake_Risk'] = (df_storm['Accel_X'].abs() + df_storm['Accel_Y'].abs()) / 1000
df_storm['Storm_Score'] = (df_storm['Sound_Risk'] + df_storm['Shake_Risk']) / 2

print("New Storm Score:", df_storm['Storm_Score'].max())

# --- SCENARIO 4: IRRIGATION SYSTEM ---
# "What if soil moisture never drops below 500?"

df_water = df.copy()

# Force moisture to be at least 500
df_water['SoilMoisture'] = df_water['SoilMoisture'].clip(lower=500)

# Re-run CO2 Efficiency
df_water['Efficiency'] = (df_water['SoilMoisture'] / 10) - df_water['Temp(C)']
df_water['Efficiency'] = df_water['Efficiency'].clip(0, 100)

print("Original Avg Efficiency:", df['Efficiency'].mean())
print("Irrigated Avg Efficiency:", df_water['Efficiency'].mean())

'''