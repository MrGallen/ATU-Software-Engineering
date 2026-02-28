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

print("--- SCENARIO 1 RESULTS ---")
print(f"Average Non-Storm Score: {df['Storm_Score'].mean():.2f}")
print(f"Average Storm Score: {df_typhoon['Storm_Score'].mean():.2f}")
print("Number of Warnings:", df_typhoon[df_typhoon['Alert'] == "STORM WARNING"].shape[0])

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
print(f"Average Storm Score: {df['Storm_Score'].mean():.2f}")
print(f"Average Storm Score: {df_noise['Storm_Score'].mean():.2f}")
print("Number of Warnings:", df_noise[df_noise['Alert'] == "STORM WARNING"].shape[0])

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

# --- CREATING THE SIMULATION ---
df_drought = df.copy()

# WHAT-IF: Temp increases by 10 degrees AND Soil dries out (drops by 200)
df_drought['Temp(C)'] = df_drought['Temp(C)'] + 10
df_drought['SoilMoisture'] = df_drought['SoilMoisture'] - 200

# Prevent impossible numbers (Moisture can't be negative)
df_drought['SoilMoisture'] = df_drought['SoilMoisture'].clip(lower=0)

# --- RE-RUN WILDFIRE LOGIC ---
# 1. Recalculate Risks with new data
df_drought['Temp_Risk'] = (df_drought['Temp(C)'] / 40) * 100
df_drought['Humid_Risk'] = 100 - df_drought['Humidity(%)']
df_drought['Soil_Risk'] = ((1023 - df_drought['SoilMoisture']) / 1023) * 100

# 2. Final Probability
df_drought['Wildfire_Chance'] = (df_drought['Temp_Risk'] + df_drought['Humid_Risk'] + df_drought['Soil_Risk']) / 3

# --- COMPARE RESULTS ---
print("--- SCENARIO 1: DROUGHT IMPACT ---")
print(f"Original Avg Wildfire Risk: {((df['Temp(C)']/40)*100 + (100-df['Humidity(%)']) + ((1023-df['SoilMoisture'])/1023)*100).mean()/3:.1f}%")
print(f"Scenario Avg Wildfire Risk: {df_drought['Wildfire_Chance'].mean():.1f}%")

# Show a specific row to see the jump
print("\nSpecific Row Comparison (Row 50):")
print(f"New Temp: {df_drought['Temp(C)'].iloc[50]} | New Moisture: {df_drought['SoilMoisture'].iloc[50]}")
print(f"New Risk Score: {df_drought['Wildfire_Chance'].iloc[50]:.1f}%")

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
        if temp > 20:
            return "Sunny / Hot"
        else:
            return "Clear & Cold"
    

# 3. Apply the prediction to every row
df['Weather_Forecast'] = df.apply(predict_weather, axis=1)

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

# THE SIMPLEST MODEL:
# 1. Convert Moisture (1023) to a percentage (100) -> Divide by 10
# 2. Subtract Temperature because heat reduces efficiency.
# --- PART A: ORIGINAL SCENARIO ---
# Calculate Original Efficienc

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
print(df_warming)
print(warming_total)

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

# 1. Calculate how much "Spare Water" we have above the danger zone (200)
df['Spare_Water'] = df['SoilMoisture'] - 200

# 2. Predict Survival Time
# We divide spare water by temperature (assuming Hotter = Faster Drying)
df['Hours_To_Wilt'] = df['Spare_Water'] / df['Temp(C)']

# Clean up negative numbers (meaning it's already dead)
df['Hours_To_Wilt'] = df['Hours_To_Wilt'].clip(lower=0).round(1)

# 1. Create a copy
df_heat = df.copy()

# 2. Modify Variable: Double the temperature
df_heat['Temp(C)'] = df_heat['Temp(C)'] + 2

# 3. Re-run Survival Logic
df_heat['Spare_Water'] = df_heat['SoilMoisture'] - 200
df_heat['Hours_To_Wilt'] = df_heat['Spare_Water'] / df_heat['Temp(C)']
df_heat['Hours_To_Wilt'] = df_heat['Hours_To_Wilt'].clip(lower=0).round(1)

# 4. Compare Results
print("--- SCENARIO 1 RESULTS (Heat Dome) ---")
# Compare the average survival time
print(f"Original Avg Survival Time: {df['Hours_To_Wilt'].mean():.1f} hours")
print(f"Heat Dome Avg Survival Time: {df_heat['Hours_To_Wilt'].mean():.1f} hours")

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

# 1. Create a copy
df_logged = df.copy()

# 2. Modify Variable: Max sunlight everywhere
df_logged['Light(0-255)'] = 20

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

# Simple Model: Multiply Light by Temperature
# Higher number = Higher stress on the leaves
df['Scorch_Index'] = df['Light(0-255)'] * df['Temp(C)']

def check_scorch(index):
    if index > 5000:
        return "WARNING: Leaf Scorch Risk"
    return "Safe"

df['Scorch_Alert'] = df['Scorch_Index'].apply(check_scorch)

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

#print(df)

# Save the main dataframe to a new CSV file
df.to_csv('forest_risk_results.csv', index=False)

#print("Success! Saved results to 'forest_risk_results.csv'")




