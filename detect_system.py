
import psutil
import platform
import subprocess
import os

def get_system_info():
    # RAM in GB
    ram_gb = round(psutil.virtual_memory().total / (1024 ** 3))
    
    # CPU cores
    cpu_cores = psutil.cpu_count(logical=True)
    
    # OS
    os_name = platform.system()
    
    # Detect GPU (RX/NVIDIA) via Windows command or AMD ROCm/NVIDIA CLI
    gpu_names = []
    if os_name == "Windows":
        try:
            gpu_info = subprocess.check_output("wmic path win32_VideoController get name", shell=True, stderr=subprocess.DEVNULL)
            gpu_info = gpu_info.decode().splitlines()
            gpu_names = [g.strip() for g in gpu_info if g.strip() and "Name" not in g]
            if not gpu_names:
                gpu_names = ["Not Detected"]
        except FileNotFoundError:
            gpu_names = ["WMIC not found in system PATH. GPU detection unavailable."]
        except subprocess.CalledProcessError:
            gpu_names = ["GPU detection failed (WMIC error)."]
        except Exception:
            gpu_names = ["Error Detecting GPU"]
    # Add more robust GPU detection for Linux/MacOS if needed
    
    return {
        "ram_gb": ram_gb,
        "cpu_cores": cpu_cores,
        "gpu_names": gpu_names,
        "os": os_name
    }

def select_model(system_info):
    ram = system_info['ram_gb']
    gpu = system_info['gpu_names']
    
    # Check if there's any GPU detected
    has_gpu = any(g for g in gpu)

    if ram >= 16 and has_gpu:
        return "gemma3"  # best for your PC
    elif ram >= 8:
        return "phi3"     # average desktop fallback
    else:
        return "llama3-small"  # ultra-light for minimal specs

if __name__ == '__main__':
    info = get_system_info()
    selected_model = select_model(info)
    
    # Output only the selected model for batch script
    print(selected_model)
