import socket
import threading
import json
import datetime
import argparse
import sys

# Configuration
LOG_FILE = "honeypot_logs.json"

def log_connection(client_ip, port, data):
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "remote_ip": client_ip,
        "port": port,
        "data": data.strip() if data else "CONNECTION_ESTABLISHED"
    }
    
    print(f"[*] Alert: {client_ip} accessed port {port} - Payload: {data.strip()[:50]}")
    
    try:
        with open(LOG_FILE, "a") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception as e:
        print(f"[-] Error writing Log: {e}")

def handle_client(client_socket, client_address, port):
    ip, _ = client_address
    print(f"[+] Connection from {ip} on port {port}")
    
    try:
        # Basic Emulation
        if port in [21, 2121]: # FTP
            client_socket.send(b"220 FTP Server Ready\r\n")
        elif port in [22, 2222]: # SSH
            client_socket.send(b"SSH-2.0-OpenSSH_7.9\r\n")   
        elif port in [80, 8080]: # HTTP
            http_response = (
                b"HTTP/1.1 200 OK\r\n"
                b"Server: Apache/2.4.41 (Ubuntu)\r\n"
                b"Content-Type: text/html\r\n"
                b"Content-Length: 156\r\n"
                b"Connection: close\r\n"
                b"\r\n"
                b"<html><head><title>Admin Login</title></head>"
                b"<body><h1>Restricted Access</h1>"
                b"<form method='POST'><input name='user'><input name='pass'></form>"
                b"</body></html>"
            )
            client_socket.send(http_response)

        client_socket.settimeout(5)
        try:
            data = client_socket.recv(1024)
            if data:
                log_connection(ip, port, data.decode('utf-8', 'ignore'))
        except socket.timeout:
            log_connection(ip, port, "") # Log connection even if no data sent
            
    except Exception as e:
        print(f"[-] Error handling client {ip}: {e}")
    finally:
        client_socket.close()

def start_listener(port):
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(("0.0.0.0", port))
        server.listen(5)
        print(f"[*] Honeypot listening on port {port}...")
        
        while True:
            client, addr = server.accept()
            client_handler = threading.Thread(
                target=handle_client,
                args=(client, addr, port)
            )
            client_handler.start()
            
    except PermissionError:
        print(f"[-] Error: Permission denied binding to port {port}. Try running as admin or use high ports (>1024).")
    except Exception as e:
        print(f"[-] Error starting listener on port {port}: {e}")

def main():
    parser = argparse.ArgumentParser(description="Real Honeypot Listener")
    parser.add_argument("--ports", nargs="+", type=int, default=[8021, 8022, 8080], 
                        help="Ports to bind to (e.g., --ports 21 22 80)")
    args = parser.parse_args()

    print("[*] Starting Honeypot Server...")
    print(f"[*] Logging to {LOG_FILE}")
    
    threads = []
    for port in args.ports:
        t = threading.Thread(target=start_listener, args=(port,))
        t.start()
        threads.append(t)
        
    for t in threads:
        t.join()

if __name__ == "__main__":
    main()
