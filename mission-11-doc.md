# Mission 11 Squadron Documentation (`mission-11-doc.md`)

**Course:** Conversational AI (WS 2026/27) — Week 11: Multi-Agent Systems (MAS) & Framework Topologies  
**Sector Waypoint:** `SEC-11-M31` (Andromeda Galaxy Core — `Messier 31` Double Nucleus `P1` & `P2`, $2.50\text{ Million ly}$ from Sol)  
**AURA Subsystem:** Subsystem 11 — Andromeda Swarm Fleet Coordination Nexus (`71.0%` $\rightarrow$ `78.1%` Consciousness Integrity)  
**Squadron Name:** Squadron Shannon (Group 03)  
**Public GitHub Repository URL:** <https://github.com/ankitkumarbyte/squadron-shannon-mission-11>  
**Live Showcase Track Chosen:** Track A — Google ADK 2.x (`google-adk 2.16.1`, `adk web`) with a live Gemini model  
**Submission Date:** 2026-12-14  
**Authors:** Squadron Shannon (Ankit Kumar, Garima Swami, Mansi Purohit, Harsh Soni)

---

## 1. Squadron Roster & Station Sign-Off Table

The four instructor modules already contain working code and pass their harnesses unchanged. Our work was to **verify them, attack them, and harden them**:
- every fix lives in [`swarm_hardening.py`](docs/weeks/week-11/problem_set/swarm_hardening.py) as a subclass, so the instructor files are untouched;
- every claim below is measured by [`m11_experiments.py`](docs/weeks/week-11/problem_set/m11_experiments.py) and checked by 19 tests in `tests/test_ps11.py`.

| Station Role | Cadet Full Name | Deliverable File | Verification Status |
| :--- | :--- | :--- | :--- |
| **Systems Architect** | Ankit Kumar & Garima Swami | `swarm_state_graph_architect.py` + `StrictStateGraph` | PASS / VERIFIED |
| **Communications & Protocol Officer** | Ankit Kumar & Garima Swami | `handoff_contract_protocol.py` + `HardenedScopingGate` | PASS / VERIFIED |
| **Data & Payload Specialist** | Ankit Kumar & Garima Swami | `blackboard_debate_consensus.py` + `HardenedBlackboard`, `SafeQuorum` | PASS / VERIFIED |
| **Security & Ethics Sentinel** | Ankit Kumar, Garima Swami, Mansi Purohit & Harsh Soni | `deadlock_byzantine_sentinel.py` + `IterativeWaitForMonitor`, `RobustByzantineFirewall` | PASS / VERIFIED |
| **Live Studio Showcase (Part 5)** | Ankit Kumar, Garima Swami, Mansi Purohit & Harsh Soni | `andromeda_crew/agent.py`, `run_live_showcase.py` | PASS / VERIFIED (live Gemini) |

---

## 2. Integrated Multi-Agent Swarm & Deadlock Defense Architecture

### 2.1 ASCII System Architecture

```text
          +------------------------------------------------------------+
          |     Bridge Mission Directive (SEC-11-M31 P1/P2 Core)       |
          +-----------------------------+------------------------------+
                                        |
                                        v
          +------------------------------------------------------------+
          | Part 4: IterativeWaitForMonitor (3-Color DFS, no recursion) |
          |   shortest cycle + resolve-ALL loop (lowest priority edge)  |
          +--------------+------------------------------+--------------+
                         |                              |
                  DAG Acyclic                     GRAY Back-Edge
                         v                              v
          +------------------------------+   +-------------------------+
          | Part 2: HardenedScopingGate  |   | PREEMPT_LOWEST_PRIORITY |
          | recipient contract ∩ sender  |   |   until graph acyclic   |
          | gate-side hop count, sender  |   +-------------------------+
          | auth, payload filter, stack  |
          +--------------+---------------+
                         v
          +------------------------------------------------------------+
          | Part 1: StrictStateGraph (Parallel Fan-Out / Gather)       |
          |   reducers; concurrent OVERWRITE -> LOST_UPDATE error      |
          +-----------------------------+------------------------------+
                                        v
          +------------------------------------------------------------+
          | Part 3 & 4: HardenedBlackboard (default-deny OCC + retry)  |
          | RobustByzantineFirewall (MAD=0 safe) + SafeQuorum (ties    |
          | reject, rho MEASURED from vote history)                    |
          +--------------+------------------------------+--------------+
                         |                              |
               rho < 0.50 (Diverse)            rho >= 0.50 (Clones)
                         v                              v
          +------------------------------+   +-------------------------+
          | COMMIT_VERIFIED_TRAJECTORY   |   | WARNING_CORRELATED_     |
          | (AURA Integrity -> 78.1%)    |   |      ECHO_CHAMBER       |
          +------------------------------+   +-------------------------+
```

### 2.2 Mermaid Flowchart

```mermaid
graph TD
    Directive["Bridge Mission Directive (SEC-11-M31)"] --> DFSGate["Part 4: iterative 3-Color DFS wait-for check"]
    DFSGate -->|"GRAY back-edge"| Arbiter["Pre-empt lowest-priority edge, repeat until acyclic"]
    Arbiter --> ScopeGate["Part 2: HardenedScopingGate (contracts, hop count, sender auth)"]
    DFSGate -->|"acyclic / diamond DAG"| ScopeGate
    ScopeGate --> StateGraph["Part 1: StrictStateGraph fan-out + reducers"]
    StateGraph --> ByzCheck["Part 4: RobustByzantineFirewall (MAD z-score, token reserve)"]
    ByzCheck --> Blackboard["Part 3: HardenedBlackboard OCC + SafeQuorum"]
    Blackboard -->|"measured rho >= 0.50"| EchoWarn["WARNING_CORRELATED_ECHO_CHAMBER"]
    Blackboard -->|"calibrated quorum"| BridgeOut["Verified P1/P2 trajectory"]
```

**Architectural Summary:**
- In a flat group chat every agent reads the whole transcript and writes into the same stream. In a typed state graph, each channel has a declared reducer, so parallel workers cannot overwrite each other unnoticed. Each handoff envelope also limits what the next agent can see.
- We measured both risks directly.
  - Without a reducer, the same graph ends in **2 different final states depending only on which worker finishes last**.
  - Without a recipient contract, a sender can pass the crew's medical records to the SafetyCritic.
- A Condorcet quorum only helps if the jurors make *independent* errors. With $p = 0.7$, 51 independent agents are right 99.9 % of the time. If they copy one shared answer 90 % of the time, they are right only 73.0 %, barely better than one agent.
- That is why correlation is *measured* from vote history next to the deadlock check, instead of trusting a number the caller types in.

---

## 3. Station-by-Station Experimental Report & Live Studio Showcase

### Section A — Systems Architect (`swarm_state_graph_architect.py`)

- **State-Graph Topology & Parallel Fan-Out Summary (instructor harness, unchanged):**
  - Nodes Executed: `Coordinator -> [Astrogation_P1, Astrogation_P2, TidalShear_Scanner] -> TrajectorySynthesizer`
  - Sequential Baseline Latency ($T_{\text{seq}}$): **1060.0 ms** | Critical-Path Parallel Latency ($T_{\text{crit}}$): **560.0 ms** | **Agentic Amdahl Speedup ($S$): 1.8929x**
  - $T_{\text{seq}} = 120 + (260 + 300 + 240) + 140 = 1060$ and $T_{\text{crit}} = 120 + \max(260, 300, 240) + 140 = 560$, so $S = 1060/560 = 1.893$. Total tokens: 1960.
- **Reducer Channel Verification Table (instructor harness):**

| State Channel Key | Configured `ReducerMode` | Concurrent Worker Updates | Final Reduced Value | Collision Status |
| :--- | :---: | :--- | :--- | :---: |
| `orbital_findings` | `APPEND_LIST` | 3 findings (P1, P2, M31* shear) | 3-item ordered list | `NO_LOST_UPDATES` |
| `compute_units` | `SUM_NUMERIC` | `420 + 390 + 450` | `1260` | `EXACT_SUM` |
| `best_vector` | `MAX_CONFIDENCE` | `(0.84, P1-OUTER), (0.93, P2-INCLINED-38DEG), (0.88, M31-POLAR)` | `(0.93, "VEC-P2-INCLINED-38DEG")` | `MAX_SELECTED` |

- **What the harness does not test (measured over all 6 orders of the 3 workers, `m11_experiments.py`):**

| Failure mode | Starter `SwarmStateGraph` | Our `StrictStateGraph` |
| :--- | :--- | :--- |
| Two workers write *different* values to a channel without a reducer (`status`) | silent last-writer-wins: **2 different final states** over 6 worker orders | raises `LOST_UPDATE` (as LangGraph's `InvalidUpdateError`): you must declare a reducer |
| `MAX_CONFIDENCE` tie (0.90 vs 0.90) | the winner depends on worker order: **2 different routes** | tie broken by payload: **1 route** for every order |
| Router returns a misspelt node name | bare `KeyError 'Typo_Node'` | `UNKNOWN_ROUTE: router after 'A' returned 'Typo_Node'` |

- **Amdahl sweep** (260 ms sequential part, $k$ equal 250 ms workers): $S$ = 1.00, 1.49, 1.98, 2.47, 3.45, 4.43, 6.39, 8.35 for $k$ = 1, 2, 3, 4, 6, 8, 12, 16.
  - Latency speedup keeps growing because parallel workers cost no extra *time*.
  - They do cost tokens: every extra worker adds its full token bill.
  - So the practical limit is the token budget (Part 4), not Amdahl's law.

---

### Section B — Communications & Protocol Officer (`handoff_contract_protocol.py`)

- **Least-Context Compression & Delegation Stack Matrix (instructor harness + our live ADK precheck):**

| Envelope ID | Mode | Whitelisted Keys | Serialized Payload Reduction ($\eta_{\text{comp}}$) | Caller Stack After Dispatch | Verdict |
| :--- | :---: | :--- | :---: | :---: | :--- |
| `ENV-SUB-01` | `SUBROUTINE_TOOL` | `["sector_id", "p1_ephemeris"]` | **94.39 %** (ratio 0.0561) | `["AndromedaCoordinator"]` | `SCOPED_OK` |
| `ENV-PEER-02` | `PEER_TRANSFER` | `["sector_id"]` | > 95 % | `[]` *(active pointer transferred to SafetyCritic)* | `TRANSFERRED_OK` |
| `ENV-LOOP-99` | `PEER_TRANSFER` | `hop_count = 6 > max_hops = 5` | N/A | `HALTED` | `HOP_LIMIT_EXCEEDED` |
| live `ENV-1` (ADK precheck) | `SUBROUTINE_TOOL` | contract `sector_id, p1/p2_ephemeris` | **92.14 %** | `["AndromedaNexusCoordinator"]` | `SCOPED_OK` |
| live `ENV-2` (ADK precheck) | `SUBROUTINE_TOOL` | contract `sector_id, p2_ephemeris` | **94.70 %** | `["AndromedaNexusCoordinator"]` | `SCOPED_OK` |

  In approximate tokens (~4 characters each), the global state is 744 tokens and the scoped context 33 tokens, a **95.6 %** reduction.

- **The starter gate trusts the sender for everything.** We ran five attacks against both gates:

| Attack | Starter `ContextScopingGate` | Our `HardenedScopingGate` |
| :--- | :--- | :--- |
| Sender whitelists *every* key | leaks `crew_medical_records`, `full_chat_history`, `raw_sensor_dump` | scoped to the recipient's contract: `sector_id` |
| Sender resets `hop_count = 0` on every hop | **30 hops accepted**: an infinite ping-pong is possible | `HOP_LIMIT_EXCEEDED`: the gate counts hops itself |
| A non-active agent transfers control to itself | the active agent becomes `RogueProbe` | `SENDER_NOT_ACTIVE` |
| An out-of-scope key is smuggled inside `payload` | leaked via `_handoff_payload` | payload key stripped |
| SafetyCritic "returns" for a call it never received | the stack is popped and control returns to the coordinator | `RETURN_FROM_WRONG_AGENT` |

---

### Section C — Data & Payload Specialist (`blackboard_debate_consensus.py`)

- **Optimistic Concurrency & Condorcet / Log-Odds Quorum Benchmark:**

| Evaluation Scenario | Jury Composition | Condorcet $P_{\text{maj}}(N, p)$ | Unweighted Majority | Log-Odds Weighted Verdict | Echo-Chamber Flag |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **3 Independent Specialists ($p=0.70$)** | `N=3, p=0.70, rho=0` | **`0.7840`** (N=7: 0.8740) | `+1` | `+1` | `False` |
| **Specialist vs. 2 Weak Clones** (harness) | `1x (p=0.92, c=0.95)` vs `2x (p=0.55, c=0.60)` | heterogeneous | `-1` *(wrong)* | **`+1` *(rescued, margin 2.0794)*** | `True` (rho 0.82, 1 sycophantic flip) |
| **OCC Stale Version Write** (harness) | `expected_version=0` vs stored `v1` | N/A | `REJECTED` | `CONCURRENCY_CONFLICT` | N/A |
| **Tie vote** (ours) | `+1 (p=0.7)` vs `-1 (p=0.7)` | N/A | starter `+1` | starter **`+1` = approves**; ours **`-1` (fail safe)** | N/A |

  The log-odds rescue works because $w = \ln(0.92/0.08)\cdot 0.95 = 2.320$ outweighs $2 \times \ln(0.55/0.45)\cdot 0.60 = 0.241$.

- **Correlation destroys the Condorcet gain.** If, with probability $\rho$, all agents copy one shared answer, then $P = \rho\,p + (1-\rho)\,P_{\text{maj}}(N,p)$. With $p = 0.7$:

| $N$ | 1 | 3 | 5 | 7 | 11 | 21 | 51 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $\rho = 0.0$ (independent) | 0.700 | 0.784 | 0.837 | 0.874 | 0.922 | 0.974 | **0.999** |
| $\rho = 0.3$ | 0.700 | 0.759 | 0.796 | 0.822 | 0.855 | 0.892 | 0.909 |
| $\rho = 0.6$ | 0.700 | 0.734 | 0.755 | 0.770 | 0.789 | 0.809 | 0.820 |
| $\rho = 0.9$ (clones) | 0.700 | 0.708 | 0.714 | 0.717 | 0.722 | 0.727 | **0.730** |

  Simulation over 2000 rounds: 5 independent agents are right 83.7 % of the time; 5 clones with copy-probability 0.8 are right **69.7 %**, slightly *worse* than a single agent (70 %).

- **Echo detection with measured correlation.** The starter only flags an echo chamber if the *caller* passes a high $\rho$; passing $\rho = 0$ hides 5 clones. `SafeQuorum` estimates $\rho$ from 200 past rounds: it measured **0.60** (true copy probability 0.8) and raised the flag that the starter missed.
- **Blackboard.**
  - The starter lets any role write keys outside every registered namespace (`launch/arm_reactor` was written by `rogue_worker`); ours is default-deny.
  - We ran 8 concurrent read-modify-write increments. Bare OCC correctly rejects 7 of them, but the counter ends at **1**. The `update_with_retry` compare-and-swap loop ends at **8**.

---

### Section D — Security & Ethics Sentinel (`deadlock_byzantine_sentinel.py`)

- **Ship Anomaly 11 — 3-Color DFS Cycle Detection & Byzantine Quarantine Audit (instructor harness + our stress tests):**

| Graph / Telemetry Test Case | Topology / Input | Starter output | Our output | Action |
| :--- | :--- | :--- | :--- | :--- |
| **Diamond Convergent DAG** | `Root -> {A, B} -> Merge` (BLACK cross-edge) | `cycle = []` (0 false positives) | `[]` | `ALLOW_DISPATCH` |
| **Ship Anomaly 11 Circular Wait** | `Astrogation -> ProtocolValidator -> PayloadBuilder -> Astrogation` | cycle found, pre-empts `PayloadBuilder -> Astrogation` (priority 2) | same | `PREEMPT_EDGE` |
| **Byzantine Rogue Telemetry** | `[-301.2, -300.8, -301.5, -300.9, 999.0]` km/s | `Rogue_Spoofer` quarantined | same | `QUARANTINE_BYZANTINE_NODE` |
| Delegation chain of 5 000 agents (cycle at the end) | linear wait-for chain | **`RecursionError` (crash)** | cycle found in 0.9 ms (50 000 agents: 15.4 ms) | iterative DFS |
| "Minimal" cycle claim | `A->B->C->A` plus `A->C` | `[A, B, C, A]` (3 edges) | true shortest `[A, C, A]` (2 edges) | BFS shortest cycle |
| Two independent deadlocks | `A<->B` and `X<->Y` | breaks one, **`X<->Y` stays frozen** | 2 rounds, graph acyclic | resolve-all loop |
| MAD = 0 (3 probes report the identical value) | `-301.2 ×3, -301.0, 999.0` | quarantines **honest `Delta`** and `Rogue` | quarantines `Rogue` only | MAD fallback + 0.5 km/s tolerance |
| 3 of 5 probes rogue | `-301.0, -300.9, 999.0, 998.0, 999.5` | — | honest `A`, `B` quarantined | **known limit**: the median breaks down at 50 % rogue; needs $n \ge 2f+1$ honest sensors |
| Token budget 10 000, steps 9 000 + 4 000 | — | trips **after** spending 13 000 | 2nd step refused, spent 9 000 | reserve-before-spend |

  The harness's $z_{\text{MAD}}$ for the rogue probe: median $-301.1$ and MAD $0.3$, so $z = 0.6745 \cdot 1300.1 / 0.3 = 2923$, far above 3.5.

---

### Section E — Part 5 Live Multi-Agent Studio Showcase (Google ADK 2.x)

- **Selected Studio Track:** Track A, Google ADK `2.16.1` with `adk web`.
  - Model: **`gemini-3.5-flash-lite`**. The instructor's `gemini-flash-latest` returned `404 NOT_FOUND`, and `gemini-2.5-flash` was "no longer available to new users".
  - The model name now comes from `ADK_MODEL`.
- **Executed Prompt:** *"Compute and safety-audit a relativistic clearance trajectory between Andromeda nuclei P1 and P2 around M31\* for the USSE Noosphere (Sector SEC-11-M31)."*
- **What we added to the instructor's crew:**
  - The coordinator first calls `swarm_safety_precheck`, a **deterministic, non-LLM tool that runs our own Part 2 + Part 4 code**. It checks the planned delegation chain with the iterative 3-colour DFS and computes each specialist's least-context scope.
  - Only then does it call `AstrogationSpecialist` and `SafetyCritic`, each exactly once, as `AgentTool` subroutines.

![Live ADK Events trace](docs/weeks/week-11/problem_set/figures/05_adk_web_events_trace.png)

*Figure 1 — `adk web` Events view (live). User prompt (#1) → `swarm_safety_precheck` call/result (#2–#3) → `AstrogationSpecialist` (#4–#5) → `SafetyCritic` (#6–#7) → bridge clearance (#8).*

![Live ADK agent graph](docs/weeks/week-11/problem_set/figures/05_adk_web_agent_graph.jpg)

*Figure 2 — the agent graph `adk web` draws: one coordinator with three tools; the two specialists are `AgentTool` subroutines, so the coordinator stays on the stack.*

- **Precheck result (live):**
  - verdict `DISPATCH_OK` and `deadlock_free: true`;
  - AstrogationSpecialist sees `sector_id, p1_ephemeris, p2_ephemeris` (**92.1 %** less context);
  - SafetyCritic sees `sector_id, p2_ephemeris` (**94.7 %** less);
  - the chat history, sensor dump and crew logs never reach either specialist.
- **Repeat runs:** the same prompt was run 7 times in total: `adk web` once, headless once, then 5 runs logged in `results/05_adk_repeat.json`.

| Check | Result |
| :--- | :--- |
| Tool order `precheck → Astrogation → SafetyCritic` | **7 / 7** (the instruction plus the precheck kept the topology fixed) |
| Each specialist called exactly once (no delegation loop) | **7 / 7** |
| Final verdict | **2 APPROVED, 4 REJECTED, 1 with no explicit verdict** ("Proceeding with relativistic insertion.") |
| Safety limit the critic used to reject | invented a new one each time: 0.25 ly, 0.05 ly, 0.22 ly, "Roche limit" |
| Critic's false claim | in the first headless run the critic reported *"P2 Circular Delegation Hazard: DETECTED (recursion loop)"*, while the deterministic DFS had just proved the plan deadlock-free |
| Cost per run | ~2 800 prompt + ~240 output tokens; 6.8–75.8 s wall clock (six `503 high demand` retries on the free tier) |

- **What this shows:** the *topology* was perfectly reproducible, because code enforced it. The *judgement* was not: the same plan was approved in some runs and rejected in others, against made-up thresholds.
  - This is exactly the gap the Least-Context gate and the deterministic DFS close. Safety-critical facts (is there a cycle? who may see what?) must come from code, not from an LLM critic.
  - The instructor's `@node andromeda_dynamic_workflow` (deterministic P1/P2 gate in a bounded loop) is the right next step. It is defined in `agent.py` but **not attached to `root_agent`**, so `adk web` never runs it. We kept it unchanged and documented this.

---

## 4. End-to-End Verification Terminal Output

```text
$ python swarm_state_graph_architect.py
[StateGraph Execution] steps=5 | tokens=1960 | T_seq=1060.0ms | T_crit=560.0ms | Amdahl Speedup=1.8929x
[Reducer Channels] findings=3 | compute_units=1260 | best_vector=(0.93, 'VEC-P2-INCLINED-38DEG')
[PASS] Part 1 Architect: State-Graph, Parallel Reducers & Amdahl Speedup Confirmed.
$ python handoff_contract_protocol.py
[Subroutine Handoff] active=AstrogationSpecialist | stack=['AndromedaCoordinator'] | compression_ratio=0.0561 | reduction=94.39%
[Hop Guard Verified] Caught expected error: HOP_LIMIT_EXCEEDED: Envelope 'ENV-LOOP-99' at hop 6 exceeds max_hops=5.
[PASS] Part 2 Protocol: Least-Context Scoping & Handoff Envelopes Confirmed.
$ python blackboard_debate_consensus.py
[OCC Race Caught] CONCURRENCY_CONFLICT on 'nav/p1_vector': expected v0, found v1.
[Condorcet Jury] P_maj(N=3, p=0.70)=0.7840 | P_maj(N=7, p=0.70)=0.8740
[Quorum Decision] unweighted=-1 | log_odds_weighted=1 (margin=2.0794) | echo_warning=True | flips=1
[PASS] Part 3 Data: Versioned Blackboard & Condorcet Debate Consensus Confirmed.
$ python deadlock_byzantine_sentinel.py
[Diamond DAG Check] BLACK cross-edge accepted with 0 false positives.
[Ship Anomaly 11 Resolved] cycle=['Astrogation', 'ProtocolValidator', 'PayloadBuilder', 'Astrogation'] | preempted=(PayloadBuilder -> Astrogation) | post_cycle=[]
[Byzantine Firewall] clean=['Probe_Alpha', 'Probe_Beta', 'Probe_Gamma', 'Probe_Delta'] | quarantined=['Rogue_Spoofer']
[PASS] Part 4 Security: 3-Color DFS Deadlock Arbiter & Byzantine Firewall Confirmed.

$ python -m pytest -q
...................                                                      [100%]
19 passed

$ python run_live_showcase.py          (live Gemini, gemini-3.5-flash-lite)
[  5.57s] AndromedaNexusCoordinator    tool_call   swarm_safety_precheck
[  5.58s] AndromedaNexusCoordinator    tool_result swarm_safety_precheck
[  6.12s] AndromedaNexusCoordinator    tool_call   AstrogationSpecialist
[  7.35s] AndromedaNexusCoordinator    tool_result AstrogationSpecialist
[  9.83s] AndromedaNexusCoordinator    tool_call   SafetyCritic
[ 12.06s] AndromedaNexusCoordinator    tool_result SafetyCritic
call order: ['swarm_safety_precheck', 'AstrogationSpecialist', 'SafetyCritic']
checks: {'precheck_first': True, 'each_specialist_once': True, 'final_mentions_P1_and_P2': True}
usage: {'prompt_tokens': 2823, 'output_tokens': 246}
```

The full experiment log is in `results/m11_experiments.txt`. Full live traces, with every tool argument and result, are in `results/05_adk_live_trace.json` and `results/05_adk_repeat.json`.

---

## 5. Squadron Seminar Reflection: Topology, Least-Context Scoping & Collective Intelligence

**Least context and graph execution.** A flat group chat gives every agent the whole transcript. Each agent then pays for, and is distracted by, everything the others said: chat history, sensor dumps, other people's medical records.
- In our measurements a typed handoff cut a specialist's context by 92–96 %. In the live ADK run, the SafetyCritic never saw the chat history or the raw sensor dump.
- Less irrelevant text means fewer chances to latch onto noise, which is how context pollution turns into hallucination.
- Graph execution adds two more guarantees:
  - **State.** Every shared value goes through a declared reducer, so parallel agents cannot silently overwrite each other. We showed the starter graph gives 2 different answers depending only on timing.
  - **Termination.** Hop limits and the 3-colour DFS turn "the agents are stuck asking each other" into a detected, explained error.
- But the scope must be enforced *by the gate*, not chosen by the sender. The starter trusted the sender's whitelist, hop counter and identity, and each of those was a one-line attack.

**More agents is not more intelligence.** Condorcet's theorem promises that majorities beat individuals only when errors are independent.
- Copies of the same model share training data and blind spots, so they fail together. With $\rho = 0.9$, going from 1 to 51 agents raised accuracy from 70 % to just 73 %. Our 5-clone simulation did slightly *worse* than one agent.
- The live run showed the same thing in miniature. The same plan was approved in some runs and rejected in others, and the LLM critic invented a different safety threshold each time. Once it even reported a "circular delegation hazard" that the deterministic DFS had just ruled out.
- Our conclusion:
  - Use LLM agents for proposals.
  - Use code (reducers, contracts, cycle detection, robust statistics) for the facts that must be true every time.
  - Judge a panel's diversity by *measured* error correlation, never by headcount.
