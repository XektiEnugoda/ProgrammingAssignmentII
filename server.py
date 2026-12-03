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
            "users": self.get_user_list,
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
        group_id = str(request.get("group_id", "1"))

        # validate the group client wants to join
        if group_id not in groups:
            self.send_message({
                "status": "error",
                "message": "Group does not exist."
            })
            return False

        group = groups[group_id]

        with server_lock:

            # check if client already joined
            if self in group["members"]:
                error = "You already joined this group."

            # check if another member has the same username
            elif any(member.username == self.username for member in group["members"]):
                error = "Username already taken."

            else:
                error = None
        
                # save existing group members
                previous_users = [
                    member.username
                    for member in group["members"]
                ]

                group["members"].append(self)               # add client to group list
                self.joined_groups.append(group_id)         # update user's list of groups for their view
                recent_messages = group["messages"][-2:]    # get the last 2 messages before client joined


                other_members = [
                    member
                    for member in group["members"]
                    if member != self
                ]
        if error:
            self.send_message({
            "status": "error",
            "message": error
            })
            return False
    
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

    def post_message(self, request):

        # get group, subject, message content/main body
        group_id = str(request.get("group_id", "1"))
        subject = request.get("subject", "")
        body = request.get("body", "")

        # check group exists and client is in it
        with server_lock:
            if (group_id not in groups
                or self not in groups[group_id]["members"]):
                is_member = False
            else:
                is_member = True
                group = groups[group_id]

                # assign unique message ID in group only
                message_id = len(group["messages"]) + 1

                # new message
                from datetime import datetime

                new_message = {
                    "id": message_id,
                    "sender": self.username,
                    "subject": subject,
                    "body": body,
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S") # YYYY-MM-DD HR:MIN:SEC
                }

                group["messages"].append(new_message)       # save message in message list
                members = list(group["members"])            # get list of current group members

        # make sure client is in the group first to send message
        if not is_member:
            self.send_message({
                 "status": "error",
                "message": "You must join this group first to send a message."
            })

            # confirm the message was posted
            self.send_message({
                "status": "success",
                "message": "Message posted successfully.",
                "message_id": message_id
            })

            # notify members about new message posted
            for member in members:
                if member != self:
                    member.send_message({
                        "type": "new_message",
                        "id": message_id,
                        "sender": self.username,
                        "subject": subject,
                        "date": new_message["date"]
                    })

    def get_user_list(self, request):
        group_id = str(request.get("group_id", 1))

        with server_lock:
            if(group_id not in groups or self not in groups[group_id]["members"]):
                user_list = None
            else:
                user_list = [
                    member.username
                    for member in groups[group_id]["members"]
                ]

        if user_list is None:
            self.send_message({
                "status": "error",
                "message": "You are not a member of this group."
            })
            return

        self.send_message({
            "status": "success",
            "users": user_list
        })

    def get_message(self, request):
        group_id = str(request.get("group_id", "1"))
        message_id = request.get("message_id")

        with server_lock:
            if(group_id not in groups or self not in groups[group_id]["members"]):
                found_message = None
                is_member = False

            else:
                is_member = True
                found_message = None

                # look through the group's messages
                for message in groups[group_id]["messages"]:
                    if message["id"] == message_id:
                        found_message = message.copy()
                        break

        if not is_member:
            self.send_message({
                "status": "error",
                "message": "You are not a member of this group."
            })
            return

        # return message if it exists
        if found_message:

            self.send_message({
                "status": "success",
                "message": found_message
            })

        else:

            self.send_message({
                "status": "error",
                "message": "Message ID not found."
            })
   
    def remove_client(self):

        with server_lock:

            for group_id in list(self.joined_groups):

                if group_id in groups:
                    if self in groups[group_id]["members"]:

                        groups[group_id]["members"].remove(self)

            self.joined_groups.clear()
    
    def leave_group(self,request):
        group_id = str(request.get("group_id",1))

        with server_lock:

            if(group_id not in groups or self not in groups[group_id]["members"]):
                is_member = False
            else:
                is_member = True

                groups[group_id]["members"].remove(self)        # remove client from members list
                self.joined_groups.remove(group_id)             # remove group from client's groups
                other_members = list(groups[group_id]["members"])

        if not is_member:
            self.send_message({
                "status": "error",
                "message": "You are not a member of this group."
            })
            return
    
        # notify other users that client left 
        for member in other_members:
            member.send_message({
                "type": "user_left",
                "username": self.username
            })

        # confirm client left the group
        self.send_message({
            "status": "success",
            "message": "You left " + groups[group_id]["name"]
        })

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()

    print(f"Server listening on port {PORT}")

    while True:
        client_socket, address = server.accept()

        handler = ClientHandler(client_socket, address)

        thread = threading.Thread(
            target=handler.handle_client,
            daemon=True
        )
        thread.start()


if __name__ == "__main__":
    main()