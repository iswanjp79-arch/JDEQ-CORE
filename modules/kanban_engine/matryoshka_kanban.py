import os
import sys
import json
import requests

class MatryoshkaKanban:
    def __init__(self):
        self.ollama_url = "http://localhost:11434/api/generate"
        
    def probe_hardware(self):
        """Mengecek kesiapan GT 730 dan RAM"""
        print("[PROBE] Memeriksa Hardware...")
        # Logika deteksi GPU dan RAM dapat ditambahkan menggunakan psutil/GPUtil
        return {"gpu_available": True, "vram_mb": 2048}

    def route_task(self, task_type, payload):
        """Memilih level Matryoshka berdasarkan jenis tugas"""
        print(f"[ROUTE] Menerima tugas: {task_type}")
        
        if task_type == "text_processing":
            # Level 0: CPU / Thin Client (Teks murni)
            print("  -> Dieksekusi di CPU (Ringan)")
            return self._cpu_task(payload)
            
        elif task_type == "matrix_math":
            # Level 1: GT 730 (CUDA Mikro)
            print("  -> Dieksekusi di GT 730 (Aljabar Linear)")
            # Placeholder untuk integrasi CuPy/PyTorch
            return {"status": "PASS", "engine": "GT_730", "result": "matrix_ok"}
            
        elif task_type == "heavy_llm":
            # Level 2: Docker Ollama (GGUF)
            print("  -> Dikirim ke Docker Ollama (LLM)")
            return self._ollama_task(payload)
            
        else:
            return {"status": "ERROR", "message": "Tugas tidak dikenali"}

    def _cpu_task(self, payload):
        return {"status": "PASS", "engine": "CPU", "length": len(payload)}

    def _ollama_task(self, prompt):
        print(f"  -> Menghubungi Ollama di Docker...")
        try:
            data = {
                "model": "qwen2.5:1.5b", # Contoh model kecil yang muat
                "prompt": prompt,
                "stream": False
            }
            response = requests.post(self.ollama_url, json=data, timeout=60)
            if response.status_code == 200:
                return {"status": "PASS", "engine": "DOCKER_OLLAMA", "response": response.json().get("response")}
            else:
                return {"status": "FAIL", "code": response.status_code}
        except Exception as e:
            return {"status": "ERROR", "message": str(e) + " (Apakah Docker Ollama menyala?)"}

if __name__ == "__main__":
    kanban = MatryoshkaKanban()
    kanban.probe_hardware()
    
    # Simulasi 3 jenis tugas
    print("\n--- SIMULASI EKSEKUSI ---")
    kanban.route_task("text_processing", "Halo MICO")
    kanban.route_task("matrix_math", "[1,2,3]")
    # kanban.route_task("heavy_llm", "Jelaskan MICO-JDEQ") # Uncomment jika Docker jalan
