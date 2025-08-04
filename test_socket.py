import socket
import sys

# MySQL default port
HOST = 'localhost'
PORT = 3306

try:
    print(f"Attempting to connect to {HOST}:{PORT} using socket...")
    # Create a socket object
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Set a timeout for the connection attempt
    s.settimeout(5) # 5 seconds timeout

    # Connect to the server
    s.connect((HOST, PORT))
    print(f"Successfully connected to {HOST}:{PORT}!")

    # Close the socket
    s.close()
    print("Socket closed.")

except socket.timeout:
    print(f"Error: Connection to {HOST}:{PORT} timed out after 5 seconds.")
    print("This usually means the server isn't listening or a firewall is blocking the connection.")
except socket.error as e:
    print(f"Error: Could not connect to {HOST}:{PORT}. Socket error: {e}")
    print("Possible reasons: Server not running, incorrect host/port, or firewall.")
except Exception as e:
    print(f"An unexpected error occurred: {e}")

sys.exit() # Ensure the script exits