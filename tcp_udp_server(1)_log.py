#!/usr/bin/env python3
"""
tcp_udp_server_log.py
Server gabungan TCP & UDP dengan log tanggal, waktu, dan komunikasi multi-client.
"""

import socket
import threading
import datetime

HOST = "172.25.26.160"
TCP_PORT = 65432
UDP_PORT = 65433

clients = {}       # client TCP
udp_clients = set()  # client UDP (alamat pengirim)

def log(msg):
    waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{waktu}] {msg}")

# ========== TCP SECTION ==========
def handle_tcp_client(conn, addr):
    log(f"[TCP] [+] Koneksi baru dari {addr}")
    conn.sendall(b"Selamat datang di server TCP.\nSilakan masukkan nickname: ")
    nickname = conn.recv(1024).decode().strip()

    if not nickname:
        log(f"[TCP] [!] {addr} tidak mengirim nickname.")
        conn.close()
        return

    clients[nickname] = conn
    log(f"[TCP] [INFO] {nickname} bergabung dari {addr}")
    conn.sendall(f"Halo {nickname}! Anda terhubung ke server.\nKetik /quit untuk keluar.\n".encode())

    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break
            message = data.decode().strip()
            log(f"[TCP] [DATA] {nickname}@{addr}: {message}")

            if message.lower() == "/quit":
                conn.sendall(b"Sampai jumpa!\n")
                break

            # Broadcast ke semua client lain
            for n, c in list(clients.items()):
                if c != conn:
                    try:
                        c.sendall(f"{nickname}: {message}\n".encode())
                    except:
                        clients.pop(n, None)

    except Exception as e:
        log(f"[TCP] [ERROR] {nickname}: {e}")
    finally:
        log(f"[TCP] [-] {nickname}@{addr} terputus.")
        conn.close()
        if nickname in clients:
            del clients[nickname]

def start_tcp_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((HOST, TCP_PORT))
    sock.listen(5)
    log(f"[TCP] Server berjalan di {HOST}:{TCP_PORT}")
    while True:
        conn, addr = sock.accept()
        threading.Thread(target=handle_tcp_client, args=(conn, addr), daemon=True).start()

# ========== UDP SECTION ==========
def start_udp_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, UDP_PORT))
    log(f"[UDP] Server berjalan di {HOST}:{UDP_PORT}")

    while True:
        data, addr = sock.recvfrom(1024)
        message = data.decode().strip()
        udp_clients.add(addr)
        log(f"[UDP] [DATA] {addr}: {message}")

        # Broadcast ke semua pengirim UDP
        for client in list(udp_clients):
            try:
                sock.sendto(f"[UDP] {addr}: {message}".encode(), client)
            except:
                udp_clients.discard(client)

# ========== MAIN ==========
def main():
    log("[SERVER] Menjalankan TCP dan UDP server...")

    tcp_thread = threading.Thread(target=start_tcp_server, daemon=True)
    udp_thread = threading.Thread(target=start_udp_server, daemon=True)

    tcp_thread.start()
    udp_thread.start()

    try:
        while True:
            pass
    except KeyboardInterrupt:
        log("[SERVER] Dihentikan secara manual.")
    finally:
        log("[SERVER] Server ditutup.")

if __name__ == "__main__":
    main()