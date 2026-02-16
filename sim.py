import socket
import time
import random
import threading
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from datetime import datetime

class HoneypotSimulator:


    def __init__(self, target_ip="127.0.0.1", intensity="medium", log_file=None, dry_run=False, target_ports=None):
        # Configuration for the simulator
        self.target_ip = target_ip
        self.intensity = intensity
        self.log_file = log_file
        self.dry_run = dry_run

        # Common ports that attackers often probe
        if target_ports:
            self.target_ports = target_ports
        else:
            self.target_ports = [21, 22, 23, 25, 80, 443, 3306, 5432]

        # Dictionary of common commands used by attackers for different services
        self.attack_patterns = {
            21: [  # FTP commands
                "USER admin\r\n",
                "PASS admin123\r\n",
                "LIST\r\n",
                "STOR malware.exe\r\n"
            ],
            22: [  # SSH attempts
                "SSH-2.0-OpenSSH_7.9\r\n",
                "admin:password123\n",
                "root:toor\n"
            ],
            80: [  # HTTP requests
                "GET / HTTP/1.1\r\nHost: localhost\r\n\r\n",
                "POST /admin HTTP/1.1\r\nHost: localhost\r\nContent-Length: 0\r\n\r\n",
                "GET /wp-admin HTTP/1.1\r\nHost: localhost\r\n\r\n"
            ]
        }
        
        # Map custom ports to standard services for attack simulation
        self.port_map = {
            21: 21, 2121: 21,
            22: 22, 2222: 22,
            80: 80, 8080: 80, 8000: 80
        }

        # Intensity settings affect the frequency and volume of simulated attacks
        self.intensity_settings = {
            "low": {"max_threads": 2, "delay_range": (1, 3)},
            "medium": {"max_threads": 5, "delay_range": (0.5, 1.5)},
        "high": {"max_threads": 10, "delay_range": (0.1, 0.5)}
        }

    def generate_fake_ip(self):
        return f"{random.randint(1, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 255)}"

    def log_activity(self, port, data, ip=None):
        if not self.log_file:
            return

        entry = {
            "timestamp": datetime.now().isoformat(),
            "remote_ip": ip or self.generate_fake_ip(),
            "port": port,
            "data": data.strip()
        }
        
        try:
            with open(self.log_file, "a") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception as e:
            print(f"[-] Error writing to log file: {e}")

    def simulate_connection(self, port):

        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)

            if not self.dry_run:
                print(f"[*] Attempting connection to {self.target_ip}:{port}")
                sock.connect((self.target_ip, port))

                banner = sock.recv(1024)
                print(f"[+] Received banner from port {port}: {banner.decode('utf-8', 'ignore').strip()}")
            else:
                print(f"[*] [DRY RUN] Simulating connection to {self.target_ip}:{port}")
                self.log_activity(port, "CONNECTION_ATTEMPT")

            # Determine which attack pattern to use based on port mapping
            attack_port = self.port_map.get(port, port)
            
            if attack_port in self.attack_patterns:
                for command in self.attack_patterns[attack_port]:
                    print(f"[*] Sending command to port {port}: {command.strip()}")
                    if not self.dry_run:
                        sock.send(command.encode())

                        try:
                            response = sock.recv(1024)
                            print(f"[+] Received response: {response.decode('utf-8', 'ignore').strip()}")
                        except socket.timeout:
                            print(f"[-] No response received from port {port}")
                    
                    self.log_activity(port, command)

                    time.sleep(random.uniform(*self.intensity_settings[self.intensity]["delay_range"]))

            sock.close()

        except ConnectionRefusedError:
            print(f"[-] Connection refused on port {port}")
        except socket.timeout:
            print(f"[-] Connection timeout on port {port}")
        except Exception as e:
            print(f"[-] Error connecting to port {port}: {e}")

    def simulate_port_scan(self):
        print(f"\n[*] Starting port scan simulation against {self.target_ip}")
        for port in self.target_ports:
            self.simulate_connection(port)
            time.sleep(random.uniform(0.1, 0.3))

    def simulate_brute_force(self, port):
        common_usernames = ["admin", "root", "user", "test"]
        common_passwords = ["password123", "admin123", "123456", "root"]

        print(f"\n[*] Starting brute force simulation against port {port}")

        for username in common_usernames:
            for password in common_passwords:
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(2)
                    if not self.dry_run:
                        sock.connect((self.target_ip, port))
                    else:
                        pass 

                    if port == 21:  # FTP
                        payload = f"USER {username}\r\n"
                        if not self.dry_run:
                            sock.send(payload.encode())
                            try:
                                sock.recv(1024)
                            except socket.timeout:
                                pass
                            sock.send(f"PASS {password}\r\n".encode())
                        self.log_activity(port, payload, ip=self.generate_fake_ip()) # Brute force often comes from same IP, but for simplicity random
                        
                    elif port == 22:  # SSH
                        payload = f"{username}:{password}\n"
                        if not self.dry_run:
                            sock.send(payload.encode())
                        self.log_activity(port, payload)

                    sock.close()
                    time.sleep(random.uniform(0.1, 0.3))

                except Exception as e:
                    print(f"[-] Error in brute force attempt: {e}")

    def run_continuous_simulation(self, duration=300):
        print(f"\n[*] Starting continuous simulation for {duration} seconds")
        print(f"[*] Intensity level: {self.intensity}")

        end_time = time.time() + duration

        with ThreadPoolExecutor(
            max_workers=self.intensity_settings[self.intensity]["max_threads"]
        ) as executor:
            while time.time() < end_time:
                # Mix of different attack patterns based on available ports
                simulation_choices = []
                for port in self.target_ports:
                     simulation_choices.append(lambda p=port: self.simulate_connection(p))
                     # Add brute force if it maps to FTP or SSH
                     mapped_port = self.port_map.get(port, port)
                     if mapped_port in [21, 22]:
                         simulation_choices.append(lambda p=port: self.simulate_brute_force(p))

                # Randomly choose and execute an attack pattern
                executor.submit(random.choice(simulation_choices))
                time.sleep(random.uniform(*self.intensity_settings[self.intensity]["delay_range"]))

def main():
    parser = argparse.ArgumentParser(description="Honeypot Attack Simulator")
    parser.add_argument("--target", default="127.0.0.1", help="Target IP address")
    parser.add_argument(
        "--intensity",
        choices=["low", "medium", "high"],
        default="medium",
        help="Simulation intensity level"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=300,
        help="Simulation duration in seconds"
    )

    parser.add_argument(
        "--target-ports",
        nargs="+",
        type=int,
        help="Specific ports to target (space separated)"
    )
    parser.add_argument(
        "--output-log",
        help="Path to output log file (JSON format)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Generate logs without making actual network connections"
    )

    args = parser.parse_args()

    simulator = HoneypotSimulator(
        target_ip=args.target, 
        intensity=args.intensity,
        log_file=args.output_log,
        dry_run=args.dry_run,
        target_ports=args.target_ports
    )

    try:
        simulator.run_continuous_simulation(args.duration)
    except KeyboardInterrupt:
        print("\n[*] Simulation interrupted by user")
    except Exception as e:
        print(f"[-] Simulation error: {e}")
    finally:
        print("\n[*] Simulation complete")

if __name__ == "__main__":
    main()