class AlertPolicy:
    def __init__(self, family_alpha: float = 0.01, active_test_count: int = 2, psi_warn: float = 0.10, psi_drift: float = 0.25, ks_drift: float = 0.15, min_cramers_v: float = 0.10, persistence_k: int = 2):
        if active_test_count <= 0: raise ValueError("active_test_count > 0")
        self.per_test_alpha = family_alpha / active_test_count
        self.psi_warn = psi_warn; self.psi_drift = psi_drift; self.ks_drift = ks_drift; self.min_cramers_v = min_cramers_v; self.persistence_k = persistence_k
        self.streaks = {}; self.active_alerts = {}

    def classify_window_signal(self, metrics: dict) -> str:
        if "psi" in metrics:
            psi = metrics["psi"]; ks_d = metrics.get("ks_d", 0.0); ks_p = metrics.get("ks_p", 1.0)
            if psi >= self.psi_drift or (ks_d >= self.ks_drift and ks_p < self.per_test_alpha): return "DRIFT"
            if psi >= self.psi_warn: return "WARN"
            return "OK"
        if "chi2" in metrics:
            p_val = metrics.get("p_value", 1.0); v_val = metrics.get("cramers_v", 0.0)
            if not metrics.get("reliable", True): return "WARN" if p_val < self.per_test_alpha else "OK"
            if p_val < self.per_test_alpha and v_val >= self.min_cramers_v: return "DRIFT"
            if p_val < self.per_test_alpha: return "WARN"
            return "OK"
        if "accuracy_drop" in metrics:
            if metrics["accuracy_drop"] >= 0.08: return "DRIFT"
            if metrics["accuracy_drop"] >= 0.04: return "WARN"
        return "OK"

    def update(self, signal_name: str, metrics: dict) -> str:
        level = self.classify_window_signal(metrics)
        if level == "DRIFT":
            streak = self.streaks.get(signal_name, 0) + 1; self.streaks[signal_name] = streak
            if streak >= self.persistence_k:
                self.active_alerts[signal_name] = True; return "ALERT"
            return "DRIFT_CANDIDATE"
        self.streaks[signal_name] = 0
        if self.active_alerts.get(signal_name, False):
            self.active_alerts[signal_name] = False; return "RESOLVED"
        return "WARN" if level == "WARN" else "OK"