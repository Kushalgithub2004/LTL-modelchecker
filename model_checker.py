import json
import networkx as nx

class LTLModelChecker:
    """
    A class that uses networkx to perform mathematical graph analysis
    for verifying LTL (Linear Temporal Logic) properties over a Kripke structure.
    """
    def __init__(self, json_file_path: str):
        self.json_file_path = json_file_path
        self.graph = nx.DiGraph()
        self._load_model()

    def _load_model(self):
        """Loads the JSON configuration and builds the directed graph."""
        with open(self.json_file_path, 'r') as f:
            data = json.load(f)

        for state in data.get('states', []):
            name = state.pop('name')
            self.graph.add_node(name, **state)

        for trans in data.get('transitions', []):
            self.graph.add_edge(trans['src'], trans['dst'])

    def verify_g_p_implies_f_q(self, p_prop: str, q_prop: str):
        """
        Validates the LTL rule: G(P -> F Q).
        Globally (G), if proposition P is true, it must eventually (F) reach a state where Q is true.
        Uses Depth-First Search (DFS) to scan for paths leading to a cycle or deadlock where Q is never satisfied.

        Returns:
            (True, None) if the property holds.
            (False, list[str]) if a violation is found, returning the counterexample path.
        """
        for node in self.graph.nodes:
            # Check if P is true in the current node
            node_data = self.graph.nodes[node]
            if node_data.get(p_prop, False):
                # P is true here, so Q MUST eventually be true.
                # Find a path where Q is always false that either ends in a deadlock or a cycle.
                visited = set()
                path = []

                def dfs(current_node):
                    if self.graph.nodes[current_node].get(q_prop, False):
                        # Reached Q, this path is good.
                        return None
                    
                    if current_node in path:
                        # Found a cycle where Q is never true!
                        return path + [current_node]
                        
                    if current_node in visited:
                        # Already explored this path, it doesn't lead to a bad cycle
                        return None

                    visited.add(current_node)
                    path.append(current_node)

                    successors = list(self.graph.successors(current_node))
                    if not successors:
                        # Deadlock state where Q is false
                        return path.copy()

                    for neighbor in successors:
                        result = dfs(neighbor)
                        if result is not None:
                            return result

                    path.pop()
                    return None

                counterexample = dfs(node)
                if counterexample:
                    return False, counterexample

        return True, None
