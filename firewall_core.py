import socket
import threading
import json
import time
from netaddr import IPNetwork, IPAddress

def load_rules():
    try:
        with open("rules.json", "r") as f:
            data = json.load(f)
            print(f"[FIREWALL] Завантажено правил: {len(data)}")
            return data
    except Exception as e:
        print(f"[FIREWALL] Не вдалося завантажити rules.json: {e}")
        return []

def save_log(entry):
    with open("firewall.log", "a") as f:
        f.write(entry + "\n")

def match_rule(rule, src_ip, dst_ip, src_port, dst_port, proto):
    if rule.get("proto") and rule["proto"] != proto:
        return False
    if rule.get("src_ip"):
        if IPAddress(src_ip) not in IPNetwork(rule["src_ip"]):
            return False
    if rule.get("dst_ip"):
        if IPAddress(dst_ip) not in IPNetwork(rule["dst_ip"]):
            return False
    if rule.get("src_port") not in (None, 0):
        if rule["src_port"] != src_port:
            return False
    if rule.get("dst_port") not in (None, 0):
        if rule["dst_port"] != dst_port:
            return False
    return True

def decide(src_ip, dst_ip, src_port, dst_port, proto):
    rules = load_rules()
    active = [r for r in rules if r.get("enabled", True)]
    ordered = sorted(active, key=lambda x: x.get("priority", 100))
    for r in ordered:
        if match_rule(r, src_ip, dst_ip, src_port, dst_port, proto):
            return r["action"], r["id"]
    return "allow", None

def handle_client(client_socket, target_host, target_port):
    try:
        src_ip, src_port = client_socket.getpeername()
    except:
        client_socket.close()
        return
    print(f"[FIREWALL] Нове з'єднання від {src_ip}:{src_port}")
    action, rule_id = decide(src_ip, target_host, src_port, target_port, "TCP")
    if action == "deny":
        print(f"[FIREWALL] БЛОКУЮ з'єднання {src_ip}:{src_port} -> {target_host}:{target_port}, правило={rule_id}")
        save_log(f"{time.time()} DENY TCP src={src_ip}:{src_port} dst={target_host}:{target_port} rule={rule_id}")
        client_socket.close()
        return
    print(f"[FIREWALL] ДОЗВОЛЯЮ з'єднання {src_ip}:{src_port} -> {target_host}:{target_port}, правило={rule_id}")
    save_log(f"{time.time()} ALLOW TCP src={src_ip}:{src_port} dst={target_host}:{target_port} rule={rule_id}")
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server_socket.connect((target_host, target_port))
    except Exception as e:
        print(f"[FIREWALL] Не вдалося під'єднатися до backend {target_host}:{target_port}: {e}")
        client_socket.close()
        server_socket.close()
        return
    def forward(src, dst, direction):
        try:
            while True:
                data = src.recv(4096)
                if not data:
                    print(f"[FIREWALL] Кінець даних у напрямку {direction}")
                    break
                dst.sendall(data)
        except Exception as e:
            print(f"[FIREWALL] Помилка у напрямку {direction}: {e}")
        src.close()
        dst.close()
    t1 = threading.Thread(target=forward, args=(client_socket, server_socket, "client->server"))
    t2 = threading.Thread(target=forward, args=(server_socket, client_socket, "server->client"))
    t1.start()
    t2.start()

def start_firewall():
    listen_ip = "127.0.0.1"
    listen_port = 9001
    target_ip = "127.0.0.1"
    target_port = 9002
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((listen_ip, listen_port))
    server.listen(5)
    print(f"[FIREWALL] Брандмауер запущено на {listen_ip}:{listen_port}, перенаправлення на {target_ip}:{target_port}")
    while True:
        client_sock, addr = server.accept()
        print(f"[FIREWALL] Отримано TCP-з'єднання від {addr[0]}:{addr[1]}")
        threading.Thread(target=handle_client, args=(client_sock, target_ip, target_port)).start()

if __name__ == "__main__":
    start_firewall()
