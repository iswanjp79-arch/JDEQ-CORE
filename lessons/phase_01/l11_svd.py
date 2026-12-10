import numpy as np
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

def run_svd():
    A = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
    U, S, Vt = np.linalg.svd(A, full_matrices=False)
    A_reconstructed = U @ np.diag(S) @ Vt
    
    if not np.allclose(A, A_reconstructed):
        raise ValueError("Rekonstruksi GAGAL.")
    
    return {
        "task_id": "MJD-TC-20261206-AG07-P01L11-SVD-101-REV2",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "matrix_A": A.tolist(),
        "singular_values": S.tolist(),
        "reconstruction_pass": True,
        "status": "VERIFIED"
    }

if __name__ == "__main__":
    ev = run_svd()
    print(json.dumps(ev, indent=2))
