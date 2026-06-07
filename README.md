# LTL-modelchecker

An Autonomous Linear Temporal Logic (LTL) Model Checking Toolchain built in Python. This project demonstrates formal verification of concurrent systems by modeling state spaces as Kripke structures, analyzing them with graph algorithms (`networkx`), and automatically applying self-healing patches when temporal logic properties are violated.

## Features
- **Kripke Structure Modeling**: Defines states, transitions, and atomic propositions natively in JSON.
- **LTL Property Verification**: Exhaustive Depth-First Search (DFS) to validate LTL properties, specifically testing `G(P -> F Q)` (Globally, P implies Eventually Q).
- **Agentic Self-Healing**: Acts as an automated orchestrator that detects starvation cycles, identifies abusive state transitions, and dynamically rewrites the transition matrix to enforce fairness.

## Architecture
The system is divided into three modular components:
1. `system_design.json`: The raw system configuration, modeling a faulty arbiter that heavily favors one client and permanently starves the other.
2. `model_checker.py`: The core verification engine (`LTLModelChecker`) that maps the JSON into a mathematical directed graph (`networkx`) and runs the verification algorithms.
3. `agent_orchestrator.py`: The master script. It runs the initial verification, parses counterexamples if the LTL rule fails, surgically edits the JSON to sever the abusive loop, and automatically re-verifies the healed system.

## Getting Started

### Prerequisites
- Python 3.x
- `networkx` library

```bash
pip install networkx
```

### Running the Orchestrator
To execute the complete toolchain, simply run:
```bash
python3 agent_orchestrator.py
```
You will see the system detect the deadlock, rewrite its own design configuration, and re-verify until it mathematically proves the property holds.

## Files
- `checker.py` - The initial prototype script (standalone).
- `system_design.json` - System definitions.
- `model_checker.py` - Core verification logic.
- `agent_orchestrator.py` - Agentic evaluation loop.
