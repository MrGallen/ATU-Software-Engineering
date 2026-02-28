import serial
import mb_detect
import time
'''CREATEFILE'''
#Import datetime for timestamp
import datetime

#CREATE THE CSV FILE
file = open("filename.csv", "w+")
# Write the header row
header = "Light,Temp,Timestamp\n"
file.write(header)
file.close()
'''CREATEFILE'''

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

    
    
# 3. Listen for data
try:
    while True:
        # Read a line of data (up to the newline character '\n')
        # The data comes in as bytes, so we decode it and strip whitespace
        line = ser.readline().decode('utf-8').strip()
        print(line)

        data = line.split(':')
        temp = data[0]
        light = data[1]          
        '''ADD TO THE FILE'''
        timestamp = datetime.datetime.now()
        
        #ADD TO THE CSV FILE
        file = open("filename.csv", "a+")
        # Write the data row
        data = f"{light},{temp},{timestamp}\n"
        file.write(data)
        file.close()
        '''ADD TO THE FILE'''

        #time.sleep(0.01) # Small delay to prevent excessive CPU usage
except KeyboardInterrupt:
    print("\n\nExiting program.")
except Exception as e:
    print(f"An error occurred during communication: {e}")
finally:
    # Always close the serial port
    if 'ser' in locals() and ser.is_open:
        ser.close()
        print("Serial connection closed.")
