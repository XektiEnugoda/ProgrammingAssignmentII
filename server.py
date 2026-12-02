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
        self.disconnect = False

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
            while not self.disconnect:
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

    def process_request(self, request):
        command = request.get("command")
        print(self.username, "requested", command)

        commands = {
            "login": self.login,
            "groups": self.get_groups,
            "join": self.join_group,
            "post": self.post_message,
            "users": self.get_users,
            "message": self.get_message,
            "leave": self.leave_group
        }

        handler = commands.get(command)
        if handler:
            handler(request)

        elif command == "quit":
            self.send_message({
                "status": "success",
                "message": "Goodbye!"
            })
            self.disconnect = True

        else:
            self.send_message({
                "status":"error",
                "message":"Unknown command."
            })

    def login(self, request):
        username = request.get("username")

        # check the username is not empty
        if not username or not username.strip():
            self.send_message({
                "status": "error",
                "message": "Username cannot be empty."
            })
            return
        
        # remove any extra spaces entered in username
        self.username = username.strip()

        # automatically join general public group
        self.join_group({"group_id": "1"})
        

    def get_groups(self, request):
        group_list =[]

        for group_id, group in groups.items():
            group_list.append({
                "id": group_id,
                "name": group["name"]
            })

        self.send_message({
            "status": "success",
            "groups": group_list
        })
