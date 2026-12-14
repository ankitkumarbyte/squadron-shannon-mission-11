---
title: "Mission 11: Multi-Agent Systems (MAS) & Framework Topologies"
date: "Due: 2027-01-04"
description: "Resolve the Twin-Nucleus Circular Delegation Deadlock by architecting a deterministic, deadlock-free swarm coordination nexus and versioned shared blackboard."
type: "problem_set"
---

# 🚀 Mission 11: Multi-Agent Systems (MAS) & Framework Topologies

> **“The intelligence of the swarm is not in the capacity of the nodes, but in the topology of their connections and the protocols of their handoffs.”**

---

## 🌌 Expedition Waypoint & Mission Parameters

*   **Course:** Conversational AI (`c-ai-course`) — *The Lovelace Deep-Space Expedition*
*   **Curriculum Phase:** Phase III: Orchestration & Protocols (Part IV: The Dawn of the Agentic Age — Opening Mission)
*   **Expedition Waypoint:** `SEC-11-M31` — **Andromeda Galaxy Core (Messier 31 / NGC 224)**
*   **Astrophysical Coordinates:** RA `00h 42m 44.3s` | Dec `+41° 16′ 09″` | **2,500,000 Light-Years from Sol** (1 Trillion Stars; eccentric **Double Nucleus `P1` & `P2`** orbiting supermassive black hole `M31*`)
*   **Target Subsystem:** **AURA Subsystem 11 — Andromeda Swarm Fleet Coordination Nexus**
*   **Consciousness Integrity Uplift:** `71.0%` $\rightarrow$ **`78.1%` Total Consciousness Integrity** (`+7.1%`)
*   **Active Threat Advisory:** **Ship Anomaly 11 — Twin-Nucleus Circular Delegation Deadlock, Context Pollution & Correlated Echo Collapse**
*   **Due Date:** `2027-01-04` (4 January 2027)

---

## 📡 System Architecture Diagram

```text
========================================================================================
[ AURA SWARM FLEET COORDINATOR ] --(Task Allocation)--> [ HYBRID STATE-GRAPH ENGINE ]
========================================================================================
                 |                                               |
        [ ROUTER GATES ]                                 [ FAN-OUT GROUPS ]
                 |                                               |
     +-----------+-----------+                     +-------------+-------------+
     |                       |                     |             |             |
[PEER_TRANSFER]        [SUBROUTINE]           [WORKER_A]    [WORKER_B]    [WORKER_C]
(Stack Replaced)       (Stack Pushed)              \             |             /
     |                       |                      \____        |        ____/
[AGENT_SPECIALIST]    [TOOL_SPECIALIST]                  \       v       /
     |                       |                       [ DETERMINISTIC REDUCER ]
     +-----------+-----------+                                   |
                 |                                               |
========================================================================================
[ 3-COLOR DFS WAIT-FOR DEADLOCK DETECTOR ]       [ VERSIONED BLACKBOARD (OPTIMISTIC) ]
                 |                                               |
         < DETECT CYCLES >                         < CONDORCET DEBATE & QUORUM >
========================================================================================
```

---

## 🚨 Mission Briefing

Welcome to the Andromeda Galaxy, Cadets. We have arrived at `SEC-11-M31`, the core of Messier 31. The gravitational dynamics here are chaotic—an eccentric double nucleus, `P1` and `P2`, orbits the central supermassive black hole `M31*`. 

Similarly, our multi-agent swarm fleet—deployed to map the core—has fallen into chaotic orbital dynamics. We are experiencing **Ship Anomaly 11**: agents are delegating tasks in infinite circles (circular delegation deadlocks), polluting shared context windows with irrelevant noise, and suffering from "Correlated Echo Collapse" where homogenous models falsely agree with each other, leading to high-confidence hallucinations.

To restore AURA's Andromeda Swarm Fleet Coordination Nexus and achieve **78.1% Consciousness Integrity**, your squad must implement the exact deterministic topology and handoff protocols used in frameworks like LangGraph and Google ADK 2.0. You will build a state-graph engine, typed handoff envelopes, a versioned shared blackboard for quorum debate, and a strict 3-Color DFS Deadlock Firewall. Finally, you will prove your topology live in Part 5.

---

## 🏛️ Station Role Directives

Divide and conquer. Each Bridge Crew station has critical deliverables:

*   **🏛️ Architect (`architect`):** Complete **Part 1**. Build the hybrid state-graph engine, model parallel fan-out/gather groups, and calculate Agentic Amdahl speedups.
*   **📡 Protocol (`protocol`):** Complete **Part 2**. Design the `HandoffEnvelope` and `ContextScopingGate` to enforce the Least-Context Principle and restrict infinite hop counts.
*   **💾 Data (`data`):** Complete **Part 3**. Implement the `VersionedBlackboard` (with optimistic concurrency) and the `DebateConsensusAggregator` using Condorcet math.
*   **🛡️ Security (`security`):** Complete **Part 4**. Construct the `WaitForGraphMonitor` using 3-Color DFS to hunt down deadlocks, and build the Byzantine Swarm Firewall.

---

## 🛠️ Step-by-Step Problem Breakdown

*(Parts 1–4 are zero-cost, standard-library Python modules modeling agent mechanics. Part 5 is a hands-on live showcase.)*

### Part 1: Systems Architect — State-Graph & Deterministic Reducer
*(File: `swarm_state_graph_architect.py`)*

To prevent concurrent agent updates from clobbering each other, we need a formal state graph and a deterministic reducer channel.

**Mathematical Requirement:**
Calculate the Agentic Amdahl speedup for parallel branches:
$$ S = \frac{T_{\text{seq}}}{T_{\text{crit}}} $$
Where $T_{\text{crit}}$ takes the `max()` latency across concurrent parallel branches, versus `sum()` for sequential hops.

**Starter Code:**
```python
import enum
from dataclasses import dataclass, field
from typing import List, Dict, Any, Callable

class ReducerMode(enum.Enum):
    OVERWRITE = 1
    APPEND_LIST = 2
    SUM_NUMERIC = 3
    MAX_CONFIDENCE = 4

@dataclass
class AgentNode:
    name: str
    handler: Callable
    simulated_latency_ms: int
    input_tokens: int = 0
    output_tokens: int = 0

class SwarmStateGraph:
    def __init__(self):
        self.nodes: Dict[str, AgentNode] = {}
        self.state: Dict[str, Any] = {}
        self.reducers: Dict[str, ReducerMode] = {}
        self.parallel_groups: List[Dict] = []
        
    def set_reducer(self, key: str, mode: ReducerMode):
        self.reducers[key] = mode
        
    def add_node(self, node: AgentNode):
        self.nodes[node.name] = node
        
    def add_parallel_group(self, source: str, worker_names: List[str], gather_target: str):
        self.parallel_groups.append({
            "source": source, "workers": worker_names, "target": gather_target
        })
        
    def apply_reduction(self, key: str, value: Any):
        # TODO: Implement the reducer logic based on self.reducers[key]
        pass
        
    def calculate_amdahl_speedup(self, seq_path: List[str], parallel_branch: List[str]) -> float:
        # TODO: Return T_seq / T_crit
        return 1.0

if __name__ == "__main__":
    # Test Suite
    graph = SwarmStateGraph()
    graph.set_reducer("findings", ReducerMode.APPEND_LIST)
    graph.apply_reduction("findings", "Anomaly detected.")
    graph.apply_reduction("findings", "Signal clear.")
    
    assert graph.state.get("findings", []) == ["Anomaly detected.", "Signal clear."]
    print("[PASS] Architect: State Graph & Reducer Channels Confirmed.")
```

### Part 2: Protocol Officer — Typed Handoffs & Context Scoping
*(File: `handoff_contract_protocol.py`)*

Unbounded agent chains lose context. We must distinguish between peer transfers and subroutine tools, and strictly compress contexts.

**Starter Code:**
```python
import enum
from dataclasses import dataclass
from typing import List, Dict, Any

class HandoffMode(enum.Enum):
    PEER_TRANSFER = 1   # Active agent pointer transfer
    SUBROUTINE_TOOL = 2 # Caller remains on stack

@dataclass
class HandoffEnvelope:
    envelope_id: str
    sender: str
    recipient: str
    mode: HandoffMode
    allowed_context_keys: List[str]
    payload: Dict[str, Any]
    required_output_fields: List[str]
    hop_count: int = 0
    max_hops: int = 5

class ContextScopingGate:
    def __init__(self):
        self.caller_stack: List[str] = []
        
    def process_handoff(self, global_state: Dict[str, Any], envelope: HandoffEnvelope) -> Dict[str, Any]:
        if envelope.hop_count > envelope.max_hops:
            raise RuntimeError("HOP_LIMIT_EXCEEDED")
            
        # TODO: Implement Least-Context Principle
        # Project global_state down to ONLY keys in envelope.allowed_context_keys
        scoped_state = {}
        
        # TODO: Manage the caller_stack based on HandoffMode
        
        return scoped_state

    def compute_compression_ratio(self, original: Dict, compressed: Dict) -> float:
        # TODO: len(compressed) / len(original)
        return 0.0

if __name__ == "__main__":
    gate = ContextScopingGate()
    env = HandoffEnvelope("E1", "Router", "Specialist", HandoffMode.SUBROUTINE_TOOL, ["task_id"], {"data": 1}, ["result"])
    state = {"task_id": "T-11", "chat_history": "massive_noise", "internal_logs": "noise"}
    
    scoped = gate.process_handoff(state, env)
    assert "chat_history" not in scoped
    assert gate.caller_stack[-1] == "Router"
    print("[PASS] Protocol: Context Scoping & Handoff Envelopes Confirmed.")
```

### Part 3: Data Specialist — Blackboard & Condorcet Consensus
*(File: `blackboard_debate_consensus.py`)*

To prevent "Lost Update" races, build a `VersionedBlackboard`. To aggregate debate trajectories, use the **Condorcet Jury Theorem** and Log-Odds Reliability-Weighted Voting:
$$ w_i = \ln\left(\frac{p_i}{1 - p_i}\right) \cdot c_i $$

**Starter Code:**
```python
import math
from typing import Dict, Any, Tuple, List

class VersionedBlackboard:
    def __init__(self):
        self.store: Dict[str, Tuple[Any, int]] = {} # {key: (value, version)}
        
    def write_optimistic(self, key: str, value: Any, expected_version: int):
        # TODO: Detect lost-update race conditions!
        # If the stored version != expected_version, raise ValueError("CONCURRENCY_CONFLICT")
        pass

class DebateConsensusAggregator:
    def compute_condorcet_probability(self, N: int, p: float) -> float:
        # TODO: Calculate Condorcet Jury Theorem majority accuracy
        # sum_{k=ceil(N/2)}^N C(N,k) p^k (1-p)^{N-k}
        return 0.0
        
    def compute_log_odds_weight(self, reliability_p: float, confidence_c: float) -> float:
        # TODO: Return ln(p / (1-p)) * c
        return 0.0
        
    def detect_echo_chamber(self, votes: List[int], correlation_rho: float) -> bool:
        # TODO: return True if correlation_rho >= 0.50
        return False

if __name__ == "__main__":
    bb = VersionedBlackboard()
    bb.store["target"] = ("Sector A", 1)
    
    try:
        bb.write_optimistic("target", "Sector B", 0)
        assert False, "Should have raised conflict!"
    except ValueError:
        pass # Expected
        
    agg = DebateConsensusAggregator()
    assert agg.detect_echo_chamber([], 0.65) is True
    print("[PASS] Data: Versioned Blackboard & Debate Consensus Confirmed.")
```

### Part 4: Security Sentinel — Deadlock Digraph & Byzantine Firewall
*(File: `deadlock_byzantine_sentinel.py`)*

Implement a **3-Color Depth-First Search (`WHITE=0`, `GRAY=1`, `BLACK=2`)** to detect delegation cycles *before* they freeze the swarm.

**Starter Code:**
```python
from typing import List, Dict, Set

class WaitForGraphMonitor:
    def __init__(self):
        self.adj: Dict[str, List[str]] = {} # u -> list of v (u waits for v)
        
    def add_wait_edge(self, u: str, v: str):
        self.adj.setdefault(u, []).append(v)
        
    def detect_cycle(self) -> List[str]:
        # TODO: Implement 3-Color DFS to find cycles and extract the exact minimal cycle path
        # Return path, e.g. ['Astrogation', 'Validator', 'Astrogation'], or [] if no cycle
        color = {} # 0: WHITE, 1: GRAY, 2: BLACK
        return []

class ByzantineSwarmFirewall:
    def check_z_score(self, telemetry_val: float, median: float, mad: float) -> bool:
        # TODO: Quarantine if z-score deviation > threshold
        return False

if __name__ == "__main__":
    monitor = WaitForGraphMonitor()
    monitor.add_wait_edge("Astrogation", "SchemaValidator")
    monitor.add_wait_edge("SchemaValidator", "PayloadBuilder")
    monitor.add_wait_edge("PayloadBuilder", "Astrogation")
    
    cycle = monitor.detect_cycle()
    # assert len(cycle) > 0
    print("[PASS] Security: 3-Color DFS Wait-For Graph Monitor Ready.")
```

### Part 5: Squadron Live Studio Showcase (Google ADK 2.0 OR Antigravity) & Unified Report
Your squadron must orchestrate a live Multi-Agent workflow using **one** of the two official Studio Tracks below, capture the live visual execution trace, and compile all deliverables into `mission-11-doc.pdf`.

#### Track A: Google Agent Development Kit — ADK 2.0 (`adk web` Visual Trace Studio)
Using `google-adk` (grounded in `https://adk.dev/workflows/` and `https://adk.dev/graphs/dynamic/`), define a Coordinator with `AgentTool` / `sub_agents` specialists and an ADK 2.0 `@node` bounded dynamic verification loop:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1  |  macOS/Linux: source .venv/bin/activate
pip install google-adk
$env:GOOGLE_API_KEY="YOUR_FREE_AI_STUDIO_GEMINI_API_KEY"
```

Create `andromeda_crew/__init__.py` (`from . import agent`) and `andromeda_crew/agent.py`:

```python
from google.adk import Context, Event
from google.adk.agents import LlmAgent
from google.adk.tools import agent_tool
from google.adk.workflow import node

astrogation_specialist = LlmAgent(
    name="AstrogationSpecialist",
    model="gemini-flash-latest",
    description="Computes relativistic P1/P2 double-nucleus orbital clearance vectors in SEC-11-M31.",
    instruction="Propose a safe orbital vector around Andromeda M31* (P1/P2) with velocity_kms and clearance_ly.",
)

safety_critic = LlmAgent(
    name="SafetyCritic",
    model="gemini-flash-latest",
    description="Audits candidate orbital plans for tidal shear and deadlock hazards.",
    instruction="Audit {draft_plan} against findings {lint_findings} and output a hardened trajectory.",
)

@node(name="deterministic_telemetry_gate")
async def verify_orbital_bounds(ctx: Context, draft_plan: str) -> dict:
    # Deterministic non-LLM check interleaved inside an ADK 2.0 Dynamic Workflow
    missing = [kw for kw in ("P1", "P2") if kw not in draft_plan]
    return {"findings": "" if not missing else f"Missing double-nucleus reference(s): {missing}"}

@node(rerun_on_resume=True)
async def andromeda_dynamic_workflow(ctx: Context, mission_query: str):
    draft = await ctx.run_node(astrogation_specialist, mission_query)
    gate = await ctx.run_node(verify_orbital_bounds, draft)
    rounds = 0
    while gate["findings"] and rounds < 3:
        rounds += 1
        yield Event(state={"draft_plan": draft, "lint_findings": gate["findings"], "round": rounds})
        draft = await ctx.run_node(safety_critic, {"draft_plan": draft, "lint_findings": gate["findings"]})
        gate = await ctx.run_node(verify_orbital_bounds, draft)
    yield Event(output=draft)

# Coordinator exposing specialists via AgentTool for interactive inspection in `adk web`
root_agent = LlmAgent(
    name="AndromedaNexusCoordinator",
    model="gemini-flash-latest",
    description="Root Fleet Coordinator for USSE Noosphere Subsystem 11 (SEC-11-M31).",
    instruction=(
        "Coordinate Andromeda M31 double-nucleus navigation. Invoke AstrogationSpecialist first, "
        "then verify the proposed vector with SafetyCritic before issuing final bridge clearance."
    ),
    tools=[
        agent_tool.AgentTool(agent=astrogation_specialist),
        agent_tool.AgentTool(agent=safety_critic),
    ],
)
```

Launch the visual trace debugger from the parent folder of `andromeda_crew/`:
```bash
adk web
```
Open `http://localhost:8000`, select `andromeda_crew`, send a test mission prompt, and screenshot the **Events / Graph Trace** view showing your `AgentTool` calls and state updates!

#### Track B: Google Antigravity (`run_workflow` Branch Swarm, `/teamwork`, or Python SDK)
Execute a collision-free parallel multi-agent workflow inside Google Antigravity (`https://antigravity.google/docs/dynamic-workflows/`):

1. **Option B1 — Antigravity Dynamic Workflow DSL (`run_workflow` / `/teamwork`)**:
   Orchestrate role-scoped subagents in isolated `workspace="branch"` clones gated by JSON-Schema `finish` contracts:
   ```python
   # Antigravity Dynamic Workflow Script (andromeda_branch_swarm.py)
   phase("1. Lead Architect Decomposition")
   station_specs = await agent(
       "List the 4 Mission 11 Python modules and one edge-case test to verify in each.",
       schema={"type": "array", "items": {"type": "string"}},
       role="Lead Systems Architect",
       model="pro",
   )

   phase("2. Parallel Branch-Isolated Verification Swarm")
   station_reports = await parallel(
       station_specs,
       lambda spec: agent(
           f"Audit and run verification for station spec:\n{spec}",
           schema={
               "type": "object",
               "properties": {
                   "module": {"type": "string"},
                   "status": {"type": "string"},
                   "key_metric": {"type": "string"},
               },
               "required": ["module", "status", "key_metric"],
           },
           role="Bridge Station Verifier",
           workspace="branch",
           model="flash",
       ),
   )

   phase("3. Stateful Security Sentinel Sign-Off")
   sentinel = agent("You are the USSE Noosphere Security Sentinel verifying deadlock-free synthesis.", role="Security Sentinel")
   verdict = await sentinel(
       f"Synthesize station verification reports: {station_reports}",
       {"type": "object", "properties": {"approved": {"type": "boolean"}, "summary": {"type": "string"}}, "required": ["approved", "summary"]},
   )
   del sentinel
   print(verdict)
   ```
2. **Option B2 — Programmatic Multi-Agent Debate via `google-antigravity` Python SDK**:
   ```python
   import asyncio
   from google.antigravity import Agent, LocalAgentConfig

   async def run_andromeda_audit():
       cfg_arch = LocalAgentConfig(system_instructions="You are Systems Architect auditing StateGraph reducers.")
       cfg_sec = LocalAgentConfig(system_instructions="You are Security Sentinel auditing 3-color DFS deadlock safety.")
       async with Agent(cfg_arch) as arch, Agent(cfg_sec) as sec:
           r1, r2 = await asyncio.gather(
               arch.chat("Review swarm_state_graph_architect.py for parallel reducer race conditions."),
               sec.chat("Review deadlock_byzantine_sentinel.py for diamond-DAG false positives."),
           )
           for label, resp in [("Architect", r1), ("Sentinel", r2)]:
               text = "".join([tok async for tok in resp])
               print(f"[{label} Verdict]:\n{text}\n")

   if __name__ == "__main__":
       asyncio.run(run_andromeda_audit())
   ```
3. Capture a screenshot of the **Antigravity Subagents Auxiliary Pane** (or SDK terminal trace) showing concurrent subagent cards and schema-validated completions.

---

## ✅ Transit Solution Verification & Submission

Compile your team's artifacts into `mission-11-doc.pdf` containing:
1. The 4 fully verified Python scripts passing their deterministic checks.
2. The Live Execution Graph Trace Screenshot (from Track A `adk web` or Track B Antigravity Pane).
3. **Dialectic Seminar Reflection:** How does the "Least-Context Principle" and Graph-based execution drastically mitigate LLM hallucination and context pollution compared to flat conversational memory?

**Submission (Deadline: `2027-01-04` / 4 January 2027):**
1. **Moodle:** Upload your PDF summary (`mission-11-doc.pdf`) to the **Week 11 Assignment Drop-box in Moodle** before `2027-01-04`.
2. **Course Portal:** Submit the link to your GitHub repository containing all solutions on our course webpage: [https://dlearn-cai.web.app/](https://dlearn-cai.web.app/) under **Week 11 $\rightarrow$ Mission**.

### 💎 Grading Rubric (100 Points / 4 Space Crystals)
*   **Architect (20 pts):** State-graph deterministic reducers & accurate Amdahl math.
*   **Protocol (20 pts):** Valid envelope routing and context stack management.
*   **Data (20 pts):** Optimistic concurrency protection and valid Condorcet implementations.
*   **Security (20 pts):** Correct $\mathcal{O}(|V| + |E|)$ 3-Color DFS cycle extraction.
*   **Showcase & PDF (20 pts):** Successfully compiled live swarm screenshot and reflection.
