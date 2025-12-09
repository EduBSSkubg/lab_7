import socket

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("127.0.0.1", 9002))
server.listen(5)
print("[SERVER] Echo-сервер запущено на 127.0.0.1:9002")

while True:
    client, addr = server.accept()
    print(f"[SERVER] Нове з'єднання від {addr[0]}:{addr[1]}")
    data = client.recv(4096)
    if data:
        print(f"[SERVER] Отримано дані: {data.decode(errors='ignore')}")
        client.sendall(data)
        print("[SERVER] Відправлено відповідь клієнту")
    client.close()
    print("[SERVER] З'єднання закрито")
