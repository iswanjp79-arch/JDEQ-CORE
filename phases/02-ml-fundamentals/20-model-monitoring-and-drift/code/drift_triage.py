class DriftTriage:
    @staticmethod
    def triage(input_alert: bool, prediction_alert: bool, outcome_alert: bool, low_density_region: bool = False) -> dict:
        if outcome_alert and not input_alert: return {"drift_type": "CONCEPT_DRIFT", "recommendation": "COLLECT_RECENT_LABELS_FIRST", "auto_retrain": False}
        if prediction_alert and not input_alert and not outcome_alert: return {"drift_type": "PRIOR_DRIFT", "recommendation": "RECALIBRATE_OR_ADJUST_THRESHOLD", "auto_retrain": False}
        if input_alert:
            if low_density_region or outcome_alert: return {"drift_type": "COVARIATE_DRIFT_HIGH_RISK", "recommendation": "RETRAIN_CANDIDATE_RECENT_DATA", "auto_retrain": False}
            return {"drift_type": "COVARIATE_DRIFT_STABLE_OUTCOME", "recommendation": "MONITOR_ONLY", "auto_retrain": False}
        return {"drift_type": "NO_DRIFT", "recommendation": "MONITOR_ONLY", "auto_retrain": False}