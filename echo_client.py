import socket

print("[CLIENT] Підключаюсь до брандмауера 127.0.0.1:9001")
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

try:
    sock.connect(("127.0.0.1", 9001))
    print("[CLIENT] З'єднання встановлено")
    msg = b"test message"
    print(f"[CLIENT] Відправляю: {msg.decode()}")
    sock.sendall(msg)
    resp = sock.recv(4096)
    print(f"[CLIENT] Отримано відповідь: {resp.decode()}")
except Exception as e:
    print(f"[CLIENT] ПОМИЛКА при з'єднанні або передачі: {e}")
finally:
    sock.close()
    print("[CLIENT] З'єднання закрито")
