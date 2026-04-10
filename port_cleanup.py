import subprocess
import sys
import os

def kill_processes_on_ports(ports):
    """Kill processes using specified ports on Windows"""
    for port in ports:
        try:
            # Find processes using port
            result = subprocess.run(
                ['netstat', '-ano', '|', 'findstr', f':{port}'],
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0 and result.stdout.strip():
                for line in result.stdout.strip().split('\n'):
                    if line.strip() and 'LISTENING' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            pid = parts[-1]
                            try:
                                # Kill process
                                subprocess.run(['taskkill', '/PID', pid, '/F'], 
                                             capture_output=True, check=True)
                                print(f"Killed process {pid} using port {port}")
                            except subprocess.CalledProcessError:
                                print(f"Failed to kill process {pid} on port {port}")
            else:
                print(f"No process found using port {port}")
                
        except Exception as e:
            print(f"Error checking port {port}: {e}")

if __name__ == "__main__":
    # Default ports to clean up
    default_ports = [9990, 9991, 9992]
    
    if len(sys.argv) > 1:
        # Use ports from command line arguments
        ports = [int(p) for p in sys.argv[1:]]
    else:
        ports = default_ports
    
    print(f"Cleaning up processes on ports: {ports}")
    kill_processes_on_ports(ports)
    print("Port cleanup completed.")
