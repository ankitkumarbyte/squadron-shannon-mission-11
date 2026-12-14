# Mission 11: Andromeda Swarm Nexus — Multi-Agent Topologies, Handoff Contracts & Deadlock Defense

**Squadron Shannon** · 14013 Conversational AI · BTU Cottbus-Senftenberg · WS 2026/27 · Waypoint `SEC-11-M31`
Instructor reference repo: <https://github.com/Unisvet/couse-c-ai> (`mission-11/`)

The required documentation is [`mission-11-doc.md`](mission-11-doc.md) → [`mission-11-doc.pdf`](mission-11-doc.pdf) (Moodle upload; code + tests PDF in `submission/`).

## Results at a glance

| Question | Answer |
|---|---|
| Instructor harnesses (4 modules) | all `[PASS]`, files unchanged |
| Parallel workers writing an un-reduced channel | starter: **2 different final states** depending only on worker order; ours raises `LOST_UPDATE` |
| Handoff gate attacks (over-sharing, hop reset, pointer hijack, payload smuggling, fake return) | starter: **5 / 5 succeed**; ours: 5 / 5 blocked |
| Least-context scoping | 94.4 % (harness), 92–95 % in the live ADK run, 95.6 % in approx. tokens |
| Condorcet with correlated agents (p = 0.7, N = 51) | independent 0.999 → clones (ρ = 0.9) **0.730**; ρ measured from history flags the echo chamber the starter misses |
| Tie vote | starter **approves**; ours fails safe (reject) |
| 3-colour DFS | starter crashes (`RecursionError`) on a 5 000-agent chain, keeps a 2nd deadlock frozen, quarantines an honest probe when MAD = 0; ours fixes all three |
| Live ADK 2.x crew (gemini-3.5-flash-lite) | topology reproducible 7 / 7 (deterministic precheck first, each specialist once); verdict **not**: 2 approved, 4 rejected, 1 unclear — the LLM critic invents thresholds |

## Files (`docs/weeks/week-11/problem_set/`)

| File | Station | Officers |
|---|---|---|
| `swarm_state_graph_architect.py` (instructor) + `StrictStateGraph` | Systems Architect | Ankit Kumar & Garima Swami |
| `handoff_contract_protocol.py` (instructor) + `HardenedScopingGate` | Communications & Protocol Officer | Ankit Kumar & Garima Swami |
| `blackboard_debate_consensus.py` (instructor) + `HardenedBlackboard`, `SafeQuorum` | Data & Payload Specialist | Ankit Kumar & Garima Swami |
| `deadlock_byzantine_sentinel.py` (instructor) + `IterativeWaitForMonitor`, `RobustByzantineFirewall` | Security & Ethics Sentinel | Ankit Kumar, Garima Swami, Mansi Purohit & Harsh Soni |
| `swarm_hardening.py`, `m11_experiments.py` | all hardening + measurements | Ankit Kumar, Garima Swami, Mansi Purohit & Harsh Soni |
| `andromeda_crew/agent.py`, `run_live_showcase.py`, `figures/`, `results/` | Part 5 live showcase | Ankit Kumar, Garima Swami, Mansi Purohit & Harsh Soni |

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
cd docs/weeks/week-11/problem_set
python swarm_state_graph_architect.py      # (and the other three) -> [PASS]
python m11_experiments.py                  # starter vs hardened, writes results/
export GOOGLE_API_KEY=...                  # free Google AI Studio key, never committed
python run_live_showcase.py                # headless live crew + JSON trace
adk web                                    # http://localhost:8000 -> andromeda_crew
cd ../../../.. && python -m pytest -q      # 19 tests
```

## Tooling note
Developed with an AI coding agent (Claude Code) instead of Antigravity; the live showcase uses Google ADK + Gemini as required.
