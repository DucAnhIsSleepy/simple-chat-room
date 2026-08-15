import socket
import threading
import signal

HOST, PORT = "192.168.1.7", 9999

FONT_COLOR = {
    "LIGHT_GRAY": "\033[37m",
    "DARK_GRAY": "\033[90m",
    "RESET": "\033[0m",
}

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((HOST, PORT))
s.listen()

print(f"Chat room (from {HOST}:{PORT})")

clients, nicknames = [], []

def broadcast(message):
    """broadcast to all clients"""
    for client in clients:
        client.send(message)

def handle_client(client):
    """receive message from a client and broadcast it to all clients,
    if the client disconnects, remove from the clients list and broadcast to all clients"""
    while True:
        try:
            message = client.recv(4096)
            broadcast(message)
        except:
            remove_client(client)
            break

def receive_client():
    """accept new clients, ask for nickname and start a new thread"""
    print(f"Listening on {HOST}:{PORT}")
    while True:
        client, address = s.accept()

        client.send("NAME".encode("utf-8"))
        nickname = client.recv(4096).decode("utf-8")
        nicknames.append(nickname)
        clients.append(client)

        print(f"{FONT_COLOR['DARK_GRAY']}{nickname} {address} joined the chat{FONT_COLOR['RESET']}")
        broadcast(f"{FONT_COLOR['DARK_GRAY']}{nickname} joined the chat!{FONT_COLOR['RESET']}".encode("utf-8"))
        
        thread = threading.Thread(target=handle_client, args=(client,))
        thread.start()

def remove_client(client):
    index = clients.index(client)
    clients.remove(client)
    client.close()
    nickname = nicknames[index]
    broadcast(f"{FONT_COLOR['DARK_GRAY']}{nickname} left the chat!{FONT_COLOR['RESET']}".encode("utf-8"))
    nicknames.remove(nickname)

def handle_interrupt(signum, frame):
    """handle SIGINT (Ctrl+C) and close all clients"""
    print(f"\n{FONT_COLOR['DARK_GRAY']}Closing server...{FONT_COLOR['RESET']}")
    for client in clients:
        client.close()
    s.close()
    exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGINT, handle_interrupt)
    receive_client()