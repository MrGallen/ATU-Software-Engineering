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
    
def check_tree_risk(strength, sound):
    # --- CALCULATE RISK ---
    # Check for cracking sounds first (Immediate Danger)
    if sound > 150:
        return "CRITICAL: Tree is Cracking! (Sound Spike)"
    if strength > 2000:
        return "CRITICAL: Tree is Falling! (Severe Tilt)"
        # Check for 'swaying' (Moderate movement)
    if strength > 1750:
        return "WARNING: Heavy Wind / Swaying"

    return "SAFE: Tree is stable"
try:
    while True:
        line = ser.readline().decode('utf-8').strip()
        #print(line)
        data = line.split('-')
        #print(data)
        movement = int(data[1])
        sound = int(data[3])
        print(f'Movement - {movement}, Sound - {sound}')
        print(check_tree_risk(movement, sound))
        
    
except KeyboardInterrupt:
    print("\n\nExiting program.")
except Exception as e:
    print(f"An error occurred during communication: {e}")
finally:
    # Always close the serial port
    if 'ser' in locals() and ser.is_open:
        ser.close()
        print("Serial connection closed.")
        
# What if... there is a huge storm? (High Wind)
# We test a number higher than your 2000 limit.
print("What if: Heavy Storm (High Wind)?")
print(check_tree_risk(2100, 50))
print("-" * 30)

# What if... the tree snaps suddenly without wind? (Loud Noise, No Movement)
# We test high sound, but low movement.
print("What if: Sudden Crack (Loud Noise, No Wind)?")
print(check_tree_risk(500, 200))
print("-" * 30)

# What if... it's really close to the limit but shouldn't trigger? (Edge Case)
# We test numbers just below your limits (1750 and 150).
print("What if: Near Miss (Just below thresholds)?")
print(check_tree_risk(1740, 140))
print("-" * 30)

def run_scenarios():
    print("--- SCENARIO 1: The 'Slow Build' Storm ---")
    print("What if the wind starts calm and slowly gets dangerous?")
    print("-" * 55)
    
    # We hold sound constant at 50 (quiet) and increase strength
    # Range: 1500 to 2200 in steps of 100
    fake_sound = 50
    for fake_strength in range(1500, 2250, 100):
        result = check_tree_risk(fake_strength, fake_sound)
        print(f"Input: Strength {fake_strength}, Sound {fake_sound} -> Result: {result}")
        #time.sleep(0.2) # Small pause to make it readable
        
    print("\n")
    print("--- SCENARIO 2: The 'Silent Break' ---")
    print("What if the tree doesn't move, but makes a loud cracking noise?")
    print("-" * 55)

    # We hold strength constant at 1000 (stable) and increase sound
    fake_strength = 1000
    for fake_sound in range(100, 200, 20):
        result = check_tree_risk(fake_strength, fake_sound)
        print(f"Input: Strength {fake_strength}, Sound {fake_sound}  -> Result: {result}")
        
run_scenarios()