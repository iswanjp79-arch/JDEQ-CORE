import json
import hashlib
import sys
import os

def calculate_progress(manifest_path):
    with open(manifest_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    factors = data['status_factors']
    phases = data['wbs_phases']
    
    total_weight = sum(p['weight'] for p in phases.values())
    current_score = 0.0
    
    for phase_name, phase_data in phases.items():
        weight = phase_data['weight']
        status = phase_data['status']
        factor = factors.get(status, 0.0)
        current_score += (weight * factor)
        
    progress_pct = (current_score / total_weight) * 100 if total_weight > 0 else 0
    return progress_pct, data

def check_dependencies(manifest):
    sequence = ["Phase_A_Foundation", "Phase_B_Toolchain_Core", "Phase_C_AI_Compute", "Phase_D_Integration_Verification", "Phase_E_Commissioning_Handover"]
    for i in range(len(sequence)-1):
        curr_status = manifest['wbs_phases'][sequence[i]]['status']
        next_status = manifest['wbs_phases'][sequence[i+1]]['status']
        if next_status in ['IMPLEMENTED', 'VERIFIED', 'ACCEPTED', 'COMMISSIONED'] and curr_status == 'NOT_STARTED':
            return False, f"Dependency violation: {sequence[i+1]} started before {sequence[i]}"
    return True, "Dependencies OK"

if __name__ == "__main__":
    manifest_file = os.path.join(os.path.dirname(__file__), 'asi_roadmap_manifest.json')
    if not os.path.exists(manifest_file):
        print("ERROR: Manifest not found")
        sys.exit(1)
        
    progress, data = calculate_progress(manifest_file)
    dep_ok, dep_msg = check_dependencies(data)
    
    print(f"Progress: {progress:.2f}%")
    print(f"Dependency Check: {dep_msg}")
    
    if not dep_ok:
        sys.exit(1)
    sys.exit(0)