import numpy as np
import json
import hashlib
from datetime import datetime, timezone

def run_svd():
    print("[1] Membuat matriks 3x2...")
    A = np.array([[1.0, 2.0], 
                  [3.0, 4.0], 
                  [5.0, 6.0]])
    
    print("[2] Menjalankan SVD (Singular Value Decomposition)...")
    U, S, Vt = np.linalg.svd(A, full_matrices=False)
    
    print("[3] Mengecek Rekonstruksi (A == U @ diag(S) @ Vt)...")
    S_diag = np.diag(S)
    A_reconstructed = U @ S_diag @ Vt
    is_close = np.allclose(A, A_reconstructed)
    
    if not is_close:
        raise ValueError("Rekonstruksi GAGAL. Matriks tidak cocok.")
    
    print("[4] Rekonstruksi BERHASIL (PASS).")
    
    # Buat Evidence JSON
    evidence = {
        "task_id": "MJD-TC-20261206-AG07-P01L11-SVD-101-REV2",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "matrix_A": A.tolist(),
        "singular_values": S.tolist(),
        "U_shape": list(U.shape),
        "Vt_shape": list(Vt.shape),
        "reconstruction_pass": bool(is_close),
        "status": "VERIFIED"
    }
    return evidence

if __name__ == "__main__":
    ev = run_svd()
    print(json.dumps(ev, indent=2))
