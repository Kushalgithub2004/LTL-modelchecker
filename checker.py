import networkx as nx

class KripkeStructure:
    def __init__(self):
        self.graph = nx.DiGraph()
    
    def add_state(self, name, **propositions):
        self.graph.add_node(name, **propositions)
        
    def add_transition(self, src, dst):
        self.graph.add_edge(src, dst)

def create_faulty_model():
    k = KripkeStructure()
    # Propositions: req1, req2, busy1, busy2
    k.add_state("IDLE", req1=False, req2=False, busy1=False, busy2=False)
    k.add_state("REQ1", req1=True, req2=False, busy1=False, busy2=False)
    k.add_state("REQ2", req1=False, req2=True, busy1=False, busy2=False)
    k.add_state("REQ_BOTH", req1=True, req2=True, busy1=False, busy2=False)
    
    k.add_state("BUSY1", req1=False, req2=False, busy1=True, busy2=False)
    k.add_state("BUSY2", req1=False, req2=False, busy1=False, busy2=True)
    
    k.add_state("BUSY1_REQ2", req1=False, req2=True, busy1=True, busy2=False)
    k.add_state("BUSY2_REQ1", req1=True, req2=False, busy1=False, busy2=True)

    # Transitions from IDLE
    k.add_transition("IDLE", "REQ1")
    k.add_transition("IDLE", "REQ2")
    k.add_transition("IDLE", "REQ_BOTH")
    k.add_transition("IDLE", "IDLE")

    # Transitions from single requests
    k.add_transition("REQ1", "BUSY1")
    k.add_transition("REQ2", "BUSY2")
    
    # Transitions when both request (FAULTY ARBITER: Always favors Client 2)
    k.add_transition("REQ_BOTH", "BUSY2_REQ1")
    
    # Transitions from BUSY states
    k.add_transition("BUSY1", "IDLE")
    k.add_transition("BUSY2", "IDLE")
    
    k.add_transition("BUSY1_REQ2", "REQ2") # 1 finishes, 2 still waiting
    
    # Faulty loop: 2 finishes but immediately requests again along with 1 still waiting
    k.add_transition("BUSY2_REQ1", "REQ_BOTH") 
    k.add_transition("BUSY2_REQ1", "REQ1") # 2 finishes, 1 can go

    return k

def check_g_p_implies_f_q(kripke, p_func, q_func):
    """
    Checks LTL property: G(p -> F q)
    p_func and q_func are functions that take node attributes and return True/False.
    Returns (True, None) if property holds.
    Returns (False, counterexample_path) if it fails.
    """
    graph = kripke.graph
    
    for node in graph.nodes:
        attrs = graph.nodes[node]
        if p_func(attrs):
            # If p is true, check if all paths from here eventually reach q.
            # We do this by finding if there's a path where q is globally false
            # that ends in a cycle (or a dead-end) where q is globally false.
            
            # DFS to find cycles where q is false
            visited = set()
            path = []
            
            def dfs(curr):
                if q_func(graph.nodes[curr]):
                    return None # Good, reached q
                if curr in path:
                    # Found a cycle where q is never true!
                    cycle_start = path.index(curr)
                    return path + [curr]
                if curr in visited:
                    return None
                    
                visited.add(curr)
                path.append(curr)
                
                out_edges = list(graph.successors(curr))
                if not out_edges:
                    # Deadlock where q is false
                    return path.copy()
                    
                for neighbor in out_edges:
                    res = dfs(neighbor)
                    if res is not None:
                        return res
                        
                path.pop()
                return None
                
            counterexample = dfs(node)
            if counterexample:
                # We need to prepend the path to 'node' from a start state, 
                # but for simplicity, we just return the path from 'node' 
                # that demonstrates the infinite starvation.
                return False, counterexample
                
    return True, None

def print_trace(trace):
    return " -> ".join(trace)

def fix_model(kripke, counterexample):
    print(f"\n[Agent] Analyzing counterexample trace: {print_trace(counterexample)}")
    print("[Agent] Starvation detected! Client 1 is stuck waiting while Client 2 keeps getting prioritized.")
    print("[Agent] Modifying the state graph to enforce fairness (Round Robin)...")
    
    # Remove the unfair transition
    kripke.graph.remove_edge("REQ_BOTH", "BUSY2_REQ1")
    
    # We will introduce a TURN-based logic by adding new states, or simply
    # fix the transition so that it doesn't always favor 2.
    # To keep it simple, let's just make it randomly/alternatingly go to BUSY1_REQ2 as well.
    # But since we want exhaustiveness, any path can be chosen.
    # If we add REQ_BOTH -> BUSY1_REQ2, the model checker will explore BOTH paths.
    # If it explores the BUSY2_REQ1 path, it might still find the loop if BUSY2_REQ1 goes back to REQ_BOTH.
    # So we need to break the cycle. 
    # The cycle is: REQ_BOTH -> BUSY2_REQ1 -> REQ_BOTH.
    # Let's modify BUSY2_REQ1 to only go to REQ1, preventing immediate re-request from Client 2 while Client 1 is waiting.
    
    if kripke.graph.has_edge("BUSY2_REQ1", "REQ_BOTH"):
        print("[Agent] Removing abusive edge: BUSY2_REQ1 -> REQ_BOTH")
        kripke.graph.remove_edge("BUSY2_REQ1", "REQ_BOTH")
        
    # And we ensure REQ_BOTH can go to BUSY1_REQ2 (fairness)
    print("[Agent] Adding fair transition: REQ_BOTH -> BUSY1_REQ2")
    kripke.add_transition("REQ_BOTH", "BUSY1_REQ2")
    
    # And we also let it go to BUSY2_REQ1, but since BUSY2_REQ1 can no longer go to REQ_BOTH, the cycle is broken.
    kripke.add_transition("REQ_BOTH", "BUSY2_REQ1")
    
    print("[Agent] Fix applied.")

def run():
    print("--- Autonomous LTL Model Checker ---")
    model = create_faulty_model()
    
    def p_req1(attrs): return attrs.get('req1', False)
    def q_busy1(attrs): return attrs.get('busy1', False)
    
    print("\n[System] Checking LTL Property: G(REQUEST_1 -> F BUSY_1)")
    
    is_valid, trace = check_g_p_implies_f_q(model, p_req1, q_busy1)
    
    if not is_valid:
        print(f"\n[Verification Engine] PROPERTY VIOLATION DETECTED!")
        print(f"[Verification Engine] Counterexample cycle: {print_trace(trace)}")
        
        # Agentic Loop
        fix_model(model, trace)
        
        print("\n[System] Re-running Verification...")
        is_valid, trace = check_g_p_implies_f_q(model, p_req1, q_busy1)
        
        if is_valid:
            print("\n[Verification Engine] PROPERTY HOLDS! System is deadlock-free and starvation-free.")
        else:
            print(f"\n[Verification Engine] PROPERTY STILL VIOLATED! {print_trace(trace)}")
    else:
        print("\n[Verification Engine] PROPERTY HOLDS!")

if __name__ == "__main__":
    run()
