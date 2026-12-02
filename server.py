import json
import socket
import threading

HOST = "0.0.0.0"                                # Server IP 
PORT = 5000                                     # Server Port

# list of 5 groups 

groups = {
    "1":{"name":"general", "members":[], "messages":[]},
    "2":{"name":"physics", "members":[], "messages":[]},
    "3":{"name":"programming", "members":[], "messages":[]},
    "4":{"name":"calculus", "members":[], "messages":[]},
    "5":{"name":"chemistry", "members":[], "messages":[]},
}

# prevents multiple clients from simultaneously modifying data 
server_lock = threading.Lock() 

# Create instance of ClientHandler every time a client joins
class ClientHandler:
    def __init__(self, client_socket, address):
        self.client_socket = client_socket      # socket to comm. with client
        self.address = address                  # client's IP address
        self.username = None                    # client's username
        self.joined_groups = []                 # client's groups

        self.send_lock = threading.Lock()       # ensure two threads sending data to client in order

    def send_message(self, data):
        message = json.dumps(data) + "\n"

        try:
            with self.send_lock:
                self.client_socket.sendall(message.encode("utf-8"))

        except OSError:
            print("Error. Message could not be sent to", self.address)

    
def handle_client(self):
    print("New connection from:", self.address)

    try:
        # read incoming data.
        reader = self.client_socket.makefile(
            "r",
            encoding="utf-8"
        )

        # keep the connection open unless client disconnects
        while True:
            line = reader.readline()

            if not line:
                break

            try:
                request = json.loads(line)
                self.process_request(request)

            except json.JSONDecodeError:
                self.send_message({
                    "status": "error",
                    "message": "Invalid request format."
                })

    except OSError:
        print("Connection error:", self.address)

    finally:
        self.remove_client()
        self.client_socket.close()
        print("Disconnected:", self.address)
