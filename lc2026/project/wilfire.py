import mb_detect
import serial

# Returns the port name as a string (e.g., "COM3")
port = mb_detect.find()

if port:
    print(f"Connected to {port}") 
    # Example output: Connected to COM3
    
    # You can pass the variable directly to pyserial
    ser = serial.Serial(port, 115200)
else:
    print("No micro:bit found.")
    
# --- 2. THE RISK MODEL FUNCTION ---
def calculate_wildfire_risk(temp, soil_moisture):
    """
    Calculates percentage chance of fire based on Temp and Soil only.
    """
    
    # --- A. Temperature Risk ---
    # Logic: (Current Temp / 40) * 100
    # Note: If temp is 40C, risk is 100%. If 20C, risk is 50%.
    temp_risk = (temp / 40) * 100
    
    # --- B. Soil Moisture Risk ---
    # Logic: Invert the 0-1023 scale. (0 is dry/risky, 1023 is wet/safe)
    # Note: If soil is 0, risk is 100%. If soil is 1023, risk is 0%.
    soil_risk = ((1023 - soil_moisture) / 1023) * 100
    
    # --- C. Final Probability (Average) ---
    # We now divide by 2 because we only have 2 factors
    raw_chance = (temp_risk + soil_risk) / 2
    
    # --- D. Clean up (Clip to 0-100) ---
    final_chance = max(0, min(100, raw_chance))
    
    # Round to 1 decimal place
    final_chance = round(final_chance, 1)

    # --- E. Text Alert ---
    if final_chance > 75:
        alert = "EXTREME DANGER"
    elif final_chance > 50:
        alert = "High Risk"
    else:
        alert = "Safe"
        
    return final_chance, alert
    
    
try:
    while True:
        line = ser.readline().decode('utf-8').strip()

        data_value = line
        #print(f"📈 Received data: {data_value}")
        data = line.split('-')
        #print(data)
        temp = int(data[1])
        soil = int(data[3])
        print(f'Temperature - {temp}\n Soil Moisture - {soil}')
        # Run the model
        chance, status = calculate_wildfire_risk(temp, soil)
        
        # Print result
        print(f"🔥 Risk: {chance}% | Status: {status}")
        print(f"   (Temp: {temp}°C | Soil: {soil})")
        print("-" * 30)
                

except KeyboardInterrupt:
    print("\n\nExiting program.")
except Exception as e:
    print(f"An error occurred during communication: {e}")
finally:
    # Always close the serial port
    if 'ser' in locals() and ser.is_open:
        ser.close()
        print("Serial connection closed.")
