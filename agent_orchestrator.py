import json
from model_checker import LTLModelChecker

def self_healing_evaluation(json_file_path: str, trace: list):
    """
    Agentic self-healing function.
    Evaluates the trace, isolates the starvation edge,
    rewrites the transition matrix for fairness, and saves it.
    """
    print(f"\n[Agent] Evaluating trace: {' -> '.join(trace)}")
    
    # Identify the cycle/starvation. In our specific case,
    # the trace looks like REQ_BOTH -> BUSY2_REQ1 -> REQ_BOTH.
    # The instructions require us to:
    # 1. isolate the edge causing starvation (BUSY2_REQ1 -> REQ_BOTH)
    # 2. rewrite transition matrix to route 'REQ_BOTH' to 'BUSY1'
    
    print("[Agent] Starvation detected! Client 1 is permanently blocked.")
    print("[Agent] Isolating edge: BUSY2_REQ1 -> REQ_BOTH")
    print("[Agent] Rewriting transition matrix to route 'REQ_BOTH' to 'BUSY1' for fairness...")
    
    with open(json_file_path, 'r') as f:
        data = json.load(f)
        
    transitions = data.get('transitions', [])
    new_transitions = []
    
    for t in transitions:
        # Remove the starvation edge (optional, but good for breaking the cycle if we route REQ_BOTH differently)
        if t['src'] == 'BUSY2_REQ1' and t['dst'] == 'REQ_BOTH':
            continue
        
        # Rewrite REQ_BOTH transition to route to BUSY1 instead of BUSY2_REQ1
        if t['src'] == 'REQ_BOTH' and t['dst'] == 'BUSY2_REQ1':
            new_transitions.append({'src': 'REQ_BOTH', 'dst': 'BUSY1'})
            continue
            
        new_transitions.append(t)
        
    data['transitions'] = new_transitions
    
    with open(json_file_path, 'w') as f:
        json.dump(data, f, indent=2)
        
    print("[Agent] Overwrote system_design.json with self-healed logic.")

def run_orchestrator():
    json_path = 'system_design.json'
    
    print("=== Automated LTL Model Checking Toolchain ===")
    print("[Orchestrator] Loading system design from JSON...")
    checker = LTLModelChecker(json_path)
    
    print("[Orchestrator] Running initial verification pass for: G(req1 -> F busy1)")
    is_valid, trace = checker.verify_g_p_implies_f_q('req1', 'busy1')
    
    if not is_valid:
        print("\n[Orchestrator] *** PROPERTY VIOLATION CAUGHT ***")
        print(f"[Orchestrator] Counterexample path: {' -> '.join(trace)}")
        
        # Trigger agentic self-healing
        self_healing_evaluation(json_path, trace)
        
        # Reload updated JSON and re-run verification
        print("\n[Orchestrator] Reloading updated system design...")
        healed_checker = LTLModelChecker(json_path)
        
        print("[Orchestrator] Re-running verification for: G(req1 -> F busy1)")
        is_valid_healed, new_trace = healed_checker.verify_g_p_implies_f_q('req1', 'busy1')
        
        if is_valid_healed:
            print("[Orchestrator] *** VERIFICATION SUCCESSFUL ***")
            print("[Orchestrator] The mathematical proof now passes cleanly. System is healed.")
        else:
            print("[Orchestrator] Verification still failing!")
            print(f"Counterexample path: {' -> '.join(new_trace)}")
    else:
        print("\n[Orchestrator] *** VERIFICATION SUCCESSFUL ***")
        print("[Orchestrator] No violations found in the initial design.")

if __name__ == '__main__':
    run_orchestrator()
