import socket
import threading

nickname = input("Your nickname: ")
HOST, PORT = "192.168.1.7", 9999

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect((HOST, PORT))

def send_message():
    #send messages to the server
    while True:
        try:
            message = f"{nickname}: {input()}"
            print('\033[1A' + '\033[K', end='')
            s.send(message.encode("utf-8"))
        except:
            print("An error occurred!")
            s.close()
            break

def receive_message():
    #receive messages from the server
    while True:
        try:
            message = s.recv(4096).decode("utf-8")
            if message == "NAME": 
                s.send(nickname.encode("utf-8"))
            else:
                print(message)
        except:
            print("An error occurred!")
            s.close()
            break


send = threading.Thread(target=send_message)
send.start()

receive = threading.Thread(target=receive_message)
receive.start()