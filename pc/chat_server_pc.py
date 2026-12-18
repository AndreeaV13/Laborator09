# Ex 9 - serviciu "Chat" publicat de pe PC (mDNS / DNS-SD) + server TCP
# Instalare (o singura data):   pip install zeroconf
# Pornire:                      python chat_server_pc.py
# Oprire:                       Ctrl+C
import socket
import threading
from zeroconf import ServiceInfo, Zeroconf

PORT = 5003
SERVICE_TYPE = "_chatservice._tcp.local."          # acelasi tip ca in Constants.kt
SERVICE_NAME = "Chat-PC." + SERVICE_TYPE           # numele TREBUIE sa contina "Chat"


def local_ip():
    # afla IP-ul laptopului in reteaua locala (nu trimite nimic pe internet)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    finally:
        s.close()


def handle_client(conn, addr):
    print(f"[+] client conectat: {addr}")
    with conn:
        conn.sendall(b"Salut de pe PC! Scrie ceva si iti raspund.\n")
        for line in conn.makefile(encoding="utf-8", errors="replace"):
            line = line.rstrip("\n")
            print(f"[{addr[0]}] {line}")
            conn.sendall(f"PC a primit: {line}\n".encode("utf-8"))
    print(f"[-] client deconectat: {addr}")


def main():
    ip = local_ip()

    # 1. "firma" de la targ: anuntam serviciul in retea
    info = ServiceInfo(
        SERVICE_TYPE,
        SERVICE_NAME,
        addresses=[socket.inet_aton(ip)],
        port=PORT,
        properties={"desc": "EIM Chat Service (PC)"},
    )
    zc = Zeroconf()
    zc.register_service(info)
    print(f"Serviciu publicat: {SERVICE_NAME} la {ip}:{PORT}")

    # 2. serverul TCP propriu-zis (cate un thread pe client)
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", PORT))
    server.listen()
    print("Astept clienti... (Ctrl+C ca sa opresti)")
    try:
        while True:
            conn, addr = server.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\nOpresc serviciul...")
    finally:
        zc.unregister_service(info)
        zc.close()
        server.close()


if __name__ == "__main__":
    main()
