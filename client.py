import socket
import threading
from signal import signal, SIGINT
import sys

nickname = input("Your nickname: ")
HOST, PORT = "127.0.0.1", 9999
FONT_COLOR = {
    "LIGHT_GRAY": "\033[37m",
    "DARK_GRAY": "\033[90m",
    "RESET": "\033[0m",
}

QUIT_MESSAGE = "QUIT"
shutdown_event = threading.Event()

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((HOST, PORT))

def disconnect(signum=None, frame=None):
    shutdown_event.set()
    try:
        s.send(QUIT_MESSAGE.encode("utf-8"))
        s.close()
    except:
        pass
    sys.exit(0)

def send_message():
    #send messages to the server
    while not shutdown_event.is_set():
        try:
            user_input = input()
            if user_input == QUIT_MESSAGE:
                disconnect()
                break
            else:
                message = f"{nickname}: {user_input}"
                print('\033[1A' + '\033[K', end='')
                s.send(message.encode("utf-8"))
        except:
            print(f"{FONT_COLOR['DARK_GRAY']}Disconnected.{FONT_COLOR['RESET']}")
            s.close()
            break

def receive_message():
    #receive messages from the server
    while not shutdown_event.is_set():
        try:
            message = s.recv(4096).decode("utf-8")
            if message == "NAME": 
                s.send(nickname.encode("utf-8"))
            elif message == QUIT_MESSAGE:
                disconnect()
                break
            else:
                print(message)
        except:
            print(f"{FONT_COLOR['DARK_GRAY']}Disconnected.{FONT_COLOR['RESET']}")
            s.close()
            break

if __name__ == "__main__":
    signal(SIGINT, disconnect)  # Handle Ctrl+C gracefully

    send = threading.Thread(target=send_message, daemon=True)
    send.start()

    receive = threading.Thread(target=receive_message, daemon=True)
    receive.start()

    send.join()
    receive.join()