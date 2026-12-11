from collections import Counter
from drift_statistics import DriftStatistics
from alert_policy import AlertPolicy
from drift_triage import DriftTriage

class DriftMonitor:
    def __init__(self, ref_amounts: list[float], ref_channels: list[str], ref_accuracy: float):
        self.ref_amounts = list(ref_amounts); self.ref_channel_counts = dict(Counter(ref_channels)); self.ref_accuracy = ref_accuracy
        self.policy = AlertPolicy(family_alpha=0.01, active_test_count=2, persistence_k=2)
    def evaluate_window(self, curr_amounts: list[float], curr_channels: list[str], labeled_pairs: list[tuple[int, int]]) -> dict:
        psi = DriftStatistics.calculate_psi(self.ref_amounts, curr_amounts)
        ks_d, ks_p = DriftStatistics.ks_2samp(self.ref_amounts, curr_amounts)
        amount_state = self.policy.update("amount", {"psi": psi, "ks_d": ks_d, "ks_p": ks_p})
        chi_res = DriftStatistics.chi_square_test(self.ref_channel_counts, dict(Counter(curr_channels)))
        channel_state = self.policy.update("channel", chi_res)
        if labeled_pairs:
            curr_acc = sum(1 for p, t in labeled_pairs if p == t) / len(labeled_pairs)
            acc_state = self.policy.update("accuracy", {"accuracy_drop": max(0.0, self.ref_accuracy - curr_acc)})
        else:
            curr_acc = None; acc_state = "PENDING_LABELS"
        triage = DriftTriage.triage(input_alert=(amount_state == "ALERT" or channel_state == "ALERT"), prediction_alert=False, outcome_alert=(acc_state == "ALERT"))
        return {"psi": psi, "ks_d": ks_d, "ks_p": ks_p, "chi2_p": chi_res["p_value"], "cramers_v": chi_res["cramers_v"], "accuracy": curr_acc, "states": {"amount": amount_state, "channel": channel_state, "accuracy": acc_state}, "triage": triage}