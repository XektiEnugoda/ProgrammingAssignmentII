# CS4065 – Project 2: Simple Bulletin Board System

Group Member Names: Aisha Arina Jahin, Dhruv Pandey, Xekti Enugoda

## Requirements

The project requires:

- Python 3
- Java Development Kit (JDK)
- No additional Python packages or third-party libraries are required.

Both programs use built-in networking functionality: Python's `socket` and `threading` modules and Java's socket and I/O classes.

## Compilation and Execution

### 1. Start the Server

If on macOS/Linux, open a terminal in the project directory and run:

```bash
python3 server.py
```

If on Windows, open a terminal in the project directory and run:

```bash
python server.py
```

The server listens for incoming TCP connections on port `5000`.

Keep this terminal running while using the client.

### 2. Compile the Client

Open a second terminal in the same project directory and run:

```bash
javac Client.java
```

This compiles the Java client and generates `Client.class`.

### 3. Run the Client

Run:

```bash
java Client
```

The client connects to the server at `127.0.0.1` on port `5000`.

To connect multiple clients, open additional terminals and run `java Client` in each one.

### 4. Stopping the Programs

Select the Exit option in the client menu to disconnect a client.

Use `Ctrl + C` in the server terminal to stop the server.

## Usability Instructions

No additional usability instructions are required beyond the client menu and prompts. Users can log in, view available groups, join or leave groups, view group members, post messages, and retrieve messages through the interactive menu.

## Major Issues Encountered

### 1. Concurrent Access to Shared Data

Because the server handles each client in a separate thread, multiple clients may attempt to access or modify group membership and message history simultaneously.

**Solution:** A server-level thread lock was implemented to protect shared group data during operations such as joining groups, leaving groups, and posting messages. Each client also has an individual send lock to prevent simultaneous writes to the same TCP connection.

### 2. Message ID Type Mismatch

During message retrieval, requests from the Java client provided message IDs as strings, while the Python server stored message IDs as integers. This caused valid messages to return a "Message ID not found" error.

**Solution:** Both values are converted to strings before comparison, ensuring that message IDs are matched correctly regardless of their original data type.

### 3. Maintaining Multiple Group Memberships

The server needed to support users participating in multiple groups simultaneously while keeping each group's messages and membership separate.

**Solution:** Each client maintains a list of joined group IDs, while each group maintains its own member list and message history. This allows users to participate in multiple groups without mixing messages or notifications between groups.


---

**Course:** CS4065 – Computer Networks and Networked Computing  
**Project:** Project 2 – Simple Bulletin Board System  
**University:** University of Cincinnati
