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
        if not self.join_group({"group_id": "1"}):
            self.username = None
            return  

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

    def join_group(self, request):
        group_id = str(request.get("group.id", "1"))

        # validate the group user wants to join
        if group_id not in groups:
            self.send_message({
                "status": "error",
                "message": "Group does not exist."
            })
            return False

        group = groups[group_id]
        with server_lock:
            # check if user already joined
            if self in group["members"]:
                self.send_message({
                    "status": "error",
                    "message": "You already joined this group."
                })
                return False

            # check if another member has the same username
            username_exists = any(
                member.username == self.username
                for member in group["members"]
            )

            if username_exists:
                self.send_message({
                    "status": "error",
                    "message": "Username already taken."
                })
                return False

            # add user to group
                # save existing group members
            previous_users = [
                member.username
                for member in group["members"]
            ]
            group["members"].append(self)               # add user to group list
            self.joined_groups.append(group_id)         # update user's list of groups for their view
            recent_messages = group["messages"][-2:]    # get the last 2 messages efore user joined

            other_members = [
                member
                for member in groups["members"]
                if member != self
            ]

            self.send_message({
                "status": "success",
                "message": "You joined " + group["name"],
                "users": previous_users
            })

            # send last 2 most recent messages
            self.send_message({
                "status": "success",
                "type": "history",
                "messages": recent_messages
            })

            # notify group when someone joins
            for member in other_members:
                member.send_message({
                    "type": "user_joined",
                    "username": self.username
                })
            return True
        

    