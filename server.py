import json
import socket
import threading

HOST = "0.0.0.0"        # Server IP 
PORT = 5000             # Server Port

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
