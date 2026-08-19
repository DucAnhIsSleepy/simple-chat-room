import socket
import threading
from signal import signal, SIGINT

HOST, PORT = "127.0.0.1", 9999
FONT_COLOR = {
    "LIGHT_GRAY": "\033[37m",
    "DARK_GRAY": "\033[90m",
    "RESET": "\033[0m",
}

QUIT_MESSAGE = "QUIT"
shutdown_event = threading.Event()

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind((HOST, PORT))
s.listen()

print(f"Chat room (from {HOST}:{PORT})")

clients, nicknames, client_threads = [], [], [] # Shared lists used by worker threads
clients_lock = threading.Lock()  # Protect shared lists

def broadcast(message):
    """broadcast to all clients"""
    with clients_lock:
        for client in clients:
            try:
                client.send(message)
            except:
                pass

def remove_client(client):
    with clients_lock:
        if client not in clients:
            return
        index = clients.index(client)
        clients.remove(client)
        try:
            client.close()
        except:
            pass
        nickname = nicknames[index]
        nicknames.remove(nickname)
    
    # Broadcast outside the lock
    broadcast(f"{FONT_COLOR['DARK_GRAY']}{nickname} left the chat!{FONT_COLOR['RESET']}".encode("utf-8"))

def handle_client(client):
    """receive message from a client and broadcast it to all clients,
    if the client disconnects, remove from the clients list and broadcast to all clients"""
    while not shutdown_event.is_set():
        try:
            message = client.recv(4096)
            if not message or message.decode("utf-8") == QUIT_MESSAGE:
                remove_client(client)
                break
            broadcast(message)
        except:
            remove_client(client)
            break

def receive_client():
    """accept new clients, ask for nickname and start a new thread"""
    s.settimeout(1.0)  # Prevent blocking forever on accept()
    print(f"Listening on {HOST}:{PORT}")
    while not shutdown_event.is_set():
        try:
            client, address = s.accept()

            client.send("NAME".encode("utf-8"))
            nickname = client.recv(4096).decode("utf-8")
            
            with clients_lock:
                nicknames.append(nickname)
                clients.append(client)

            print(f"{FONT_COLOR['DARK_GRAY']}{nickname} {address} joined the chat{FONT_COLOR['RESET']}")
            broadcast(f"{FONT_COLOR['DARK_GRAY']}{nickname} joined the chat!{FONT_COLOR['RESET']}".encode("utf-8"))
        
            thread = threading.Thread(target=handle_client, args=(client,), daemon=True)
            thread.start()
            client_threads.append(thread)
        except socket.timeout:
            continue
        except:
            break


def disconnect(signum=None, frame=None):
    """handle SIGINT (Ctrl+C) and close all clients"""

    print(f"\n{FONT_COLOR['DARK_GRAY']}Closing server...{FONT_COLOR['RESET']}")
    shutdown_event.set()  # Signal all threads to stop
    broadcast(QUIT_MESSAGE.encode("utf-8"))
    try:
        s.close()
    except:
        pass
    
    # Wait for all client handler threads to finish
    for thread in client_threads:
        thread.join(timeout=1.0)

if __name__ == "__main__":
    signal(SIGINT, disconnect)
    receive_client()