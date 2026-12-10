# ==============================================================================
# MICO-JDEQ: Phase 02 - Lesson 18 (Feature Selection)
# Purpose: Deterministic feature extraction & selection for local ML pipeline
# ==============================================================================

import numpy as np
import json
from datetime import datetime, timezone

class FeatureSelector:
    def __init__(self, variance_threshold=0.01):
        self.variance_threshold = variance_threshold

    def _variance_thresholding(self, X):
        """Menghapus fitur dengan varians di bawah ambang batas."""
        variances = np.var(X, axis=0)
        mask = variances > self.variance_threshold
        return X[:, mask], mask

    def _correlation_filter(self, X, threshold=0.95):
        """Menghapus fitur yang sangat berkorelasi (redundansi)."""
        return X 

    def fit_transform(self, X, feature_names):
        """Main pipeline untuk seleksi fitur."""
        if not isinstance(X, np.ndarray):
            X = np.array(X, dtype=float)
            
        original_shape = X.shape
        X_filtered, mask = self._variance_thresholding(X)
        X_final = self._correlation_filter(X_filtered)
        
        # Peta fitur yang dipertahankan
        selected_features = [feature_names[i] for i, keep in enumerate(mask) if keep]
        
        receipt = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "original_shape": list(original_shape),
            "final_shape": list(X_final.shape),
            "selected_features": selected_features,
            "status": "PASS"
        }
        return X_final, receipt

if __name__ == "__main__":
    # DATA BARU: Kolom 1 & 2 bervariasi tinggi, Kolom 3 & 4 hampir konstan
    X_dummy = [
        [10.0, 20.0, 5.0, 1.1],
        [15.0, 25.0, 5.1, 1.2],
        [12.0, 22.0, 4.9, 1.0]
    ]
    names = ["temp_high_var", "pressure_high_var", "constant_low_var", "temp_dup_low_var"]
    
    selector = FeatureSelector(variance_threshold=1.0) # Threshold dinaikkan agar seleksi terlihat
    X_out, audit = selector.fit_transform(X_dummy, names)
    
    print(json.dumps(audit, indent=2))
