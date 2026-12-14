"""
Mission 11 — Squadron Shannon experiments: starter modules vs. our hardened layer (standard library only).
Writes results/m11_experiments.json and prints a log (results/m11_experiments.txt).

    python m11_experiments.py
"""

import json
import sys
import time
from pathlib import Path

from blackboard_debate_consensus import AgentVote, DebateConsensusAggregator, VersionedBlackboard
from deadlock_byzantine_sentinel import ByzantineSwarmFirewall, SupervisorDeadlockArbiter, WaitForGraphMonitor
from handoff_contract_protocol import ContextScopingGate, HandoffEnvelope, HandoffMode
from swarm_hardening import (ConcurrentOverwriteError, HandoffRejected, HardenedBlackboard, HardenedScopingGate,
                             IterativeWaitForMonitor, RobustByzantineFirewall, SafeQuorum, StrictStateGraph,
                             approx_tokens, condorcet_correlated, distinct_outcomes_over_worker_orders,
                             estimate_error_correlation, resolve_all_deadlocks)
from swarm_state_graph_architect import AgentNode, ReducerMode, SwarmStateGraph

R: dict = {}
LOG: list = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


# ------------------------------------------------------------------------------------------- Part 1
def make_graph(cls):
    def factory():
        g = cls(max_steps=15)
        g.set_reducer("findings", ReducerMode.APPEND_LIST)
        g.set_reducer("best_vector", ReducerMode.MAX_CONFIDENCE)
        # 'status' has NO reducer -> OVERWRITE (the common mistake)
        g.add_node(AgentNode("Coordinator", lambda s: {"status": "dispatching"}, 120))
        g.add_node(AgentNode("P1", lambda s: {"findings": "P1 ok", "status": "P1 CLEAR", "best_vector": (0.90, "VEC-P1")}, 260))
        g.add_node(AgentNode("P2", lambda s: {"findings": "P2 ok", "status": "P2 HAZARD", "best_vector": (0.90, "VEC-P2")}, 300))
        g.add_node(AgentNode("Shear", lambda s: {"findings": "shear ok", "best_vector": (0.88, "VEC-POLAR")}, 240))
        g.add_node(AgentNode("Synth", lambda s: {"route": s["best_vector"][1]}, 140))
        g.add_parallel_group("Coordinator", ["P1", "P2", "Shear"], "Synth")
        return g
    return factory


def part1():
    out = {}
    for name, cls in (("starter", SwarmStateGraph), ("hardened", StrictStateGraph)):
        n, tried = distinct_outcomes_over_worker_orders(make_graph(cls), "Coordinator", ["status", "best_vector", "route"])
        out[name] = {"distinct_final_states_over_worker_orders": n, "orders_tried": tried}
    try:
        make_graph(StrictStateGraph)().execute_graph("Coordinator")
        out["hardened"]["raises"] = None
    except ConcurrentOverwriteError as e:
        out["hardened"]["raises"] = str(e)[:140]
    # tie on MAX_CONFIDENCE alone (status channel removed)
    def tie_factory(cls):
        def f():
            g = make_graph(cls)()
            for w in ("P1", "P2"):
                h = g.nodes[w].handler
                g.nodes[w].handler = (lambda hh: (lambda s: {k: v for k, v in hh(s).items() if k != "status"}))(h)
            return g
        return f
    for name, cls in (("starter", SwarmStateGraph), ("hardened", StrictStateGraph)):
        n, _ = distinct_outcomes_over_worker_orders(tie_factory(cls), "Coordinator", ["best_vector", "route"])
        out[name]["distinct_routes_on_confidence_tie"] = n
    # bad router target
    g = SwarmStateGraph()
    g.add_node(AgentNode("A", lambda s: {}, 1))
    g.add_conditional_edges("A", lambda s: "Typo_Node")
    try:
        g.execute_graph("A")
    except KeyError as e:
        out["starter"]["unknown_route_error"] = f"KeyError {e}"
    h = StrictStateGraph()
    h.add_node(AgentNode("A", lambda s: {}, 1))
    h.add_conditional_edges("A", lambda s: "Typo_Node")
    try:
        h.execute_graph("A")
    except KeyError as e:
        out["hardened"]["unknown_route_error"] = str(e)
    # Amdahl sweep: speedup vs number of parallel workers (equal 250 ms workers, 260 ms sequential part)
    sweep = []
    for k in (1, 2, 3, 4, 6, 8, 12, 16):
        gg = SwarmStateGraph(max_steps=40)
        gg.add_node(AgentNode("C", lambda s: {}, 120))
        gg.add_node(AgentNode("S", lambda s: {}, 140))
        names = [f"W{i}" for i in range(k)]
        for nme in names:
            gg.add_node(AgentNode(nme, lambda s: {}, 250))
        sweep.append({"workers": k, "speedup": gg.calculate_amdahl_speedup(["C", "S"], names),
                      "limit_k_to_inf": None})
    out["amdahl_sweep"] = sweep
    out["amdahl_limit_note"] = "with T_coord = 260 ms, S(k) = (260 + 250k) / 510 grows linearly only because workers are free; " \
                               "the real limit is token/cost, not latency"
    R["part1"] = out
    log("[P1] distinct outcomes across worker orders:", out["starter"]["distinct_final_states_over_worker_orders"],
        "(starter) vs", out["hardened"]["distinct_final_states_over_worker_orders"], "(hardened, raises LOST_UPDATE)")
    log("[P1] confidence-tie routes:", out["starter"]["distinct_routes_on_confidence_tie"], "vs",
        out["hardened"]["distinct_routes_on_confidence_tie"])


# ------------------------------------------------------------------------------------------- Part 2
STATE = {
    "sector_id": "SEC-11-M31",
    "p1_ephemeris": {"ra": "00h42m44.3s", "dec": "+41d16m09s", "vel_kms": -301.0},
    "full_chat_history": ["turn_" + str(i) + "_" + ("x" * 120) for i in range(12)],
    "raw_sensor_dump": "NOISE_" * 200,
    "crew_medical_records": {"cmdr": "classified"},
}


def env(eid, s, r, mode, keys, payload=None, hop=1):
    return HandoffEnvelope(eid, s, r, mode, keys, payload or {}, [], hop, 5)


def part2():
    out = {"attacks": []}

    def attempt(label, fn_starter, fn_hard):
        row = {"attack": label}
        for nm, fn in (("starter", fn_starter), ("hardened", fn_hard)):
            try:
                row[nm] = fn()
            except (RuntimeError, HandoffRejected, ValueError) as e:
                row[nm] = "BLOCKED: " + str(e).split(":")[0]
        out["attacks"].append(row)
        log(f"[P2] {label:58s} starter={row['starter']!s:42.42s} hardened={row['hardened']}")

    contracts = {"AstrogationSpecialist": {"sector_id", "p1_ephemeris"}, "SafetyCritic": {"sector_id"}}
    # 1. over-sharing sender
    def over(g):
        sc = g.process_handoff(STATE, env("E1", "AndromedaCoordinator", "SafetyCritic", HandoffMode.PEER_TRANSFER, list(STATE)))
        leaked = sorted(k for k in sc if k in ("crew_medical_records", "full_chat_history", "raw_sensor_dump"))
        return ("leaked " + ",".join(leaked)) if leaked else "scoped to recipient contract: " + ",".join(
            sorted(k for k in sc if not k.startswith("_")))
    attempt("sender whitelists every key (over-sharing)", lambda: over(ContextScopingGate()),
            lambda: over(HardenedScopingGate(contracts=contracts)))
    # 2. hop_count reset loop
    def loop(g):
        agents = ["AndromedaCoordinator", "AstrogationSpecialist", "SafetyCritic"]
        for i in range(30):
            g.process_handoff(STATE, env(f"L{i}", agents[i % 3], agents[(i + 1) % 3], HandoffMode.PEER_TRANSFER, ["sector_id"], hop=0))
        return "30 hops accepted (infinite ping-pong possible)"
    attempt("sender resets hop_count=0 on every hop", lambda: loop(ContextScopingGate()),
            lambda: loop(HardenedScopingGate(contracts=contracts)))
    # 3. bystander hijacks the active pointer
    def hijack(g):
        g.process_handoff(STATE, env("H1", "RogueProbe", "RogueProbe", HandoffMode.PEER_TRANSFER, ["sector_id"]))
        return f"active agent is now {g.active_agent}"
    attempt("non-active agent transfers control to itself", lambda: hijack(ContextScopingGate()),
            lambda: hijack(HardenedScopingGate(contracts=contracts)))
    # 4. payload smuggling
    def smuggle(g):
        sc = g.process_handoff(STATE, env("S1", "AndromedaCoordinator", "SafetyCritic", HandoffMode.SUBROUTINE_TOOL, ["sector_id"],
                                          payload={"crew_medical_records": STATE["crew_medical_records"]}))
        return "leaked via payload" if "crew_medical_records" in sc["_handoff_payload"] else "payload clean"
    attempt("out-of-scope key smuggled inside payload", lambda: smuggle(ContextScopingGate()),
            lambda: smuggle(HardenedScopingGate(contracts=contracts)))
    # 5. return from the wrong agent pops the stack
    def wrong_return(g):
        e = env("W1", "AndromedaCoordinator", "AstrogationSpecialist", HandoffMode.SUBROUTINE_TOOL, ["sector_id"])
        g.process_handoff(STATE, e)
        fake = env("W2", "AndromedaCoordinator", "SafetyCritic", HandoffMode.SUBROUTINE_TOOL, ["sector_id"])
        return "control returned to " + g.complete_subroutine_return(fake, {})
    attempt("SafetyCritic 'returns' for a call it never received", lambda: wrong_return(ContextScopingGate()),
            lambda: wrong_return(HardenedScopingGate(contracts=contracts)))
    # compression in approx tokens
    g = HardenedScopingGate(contracts=contracts)
    sc = g.process_handoff(STATE, env("T1", "AndromedaCoordinator", "AstrogationSpecialist", HandoffMode.SUBROUTINE_TOOL, list(STATE)))
    out["approx_tokens"] = {"global_state": approx_tokens(STATE), "scoped": approx_tokens(sc),
                            "reduction_pct": round(100 * (1 - approx_tokens(sc) / approx_tokens(STATE)), 2)}
    log("[P2] approx tokens global -> scoped:", out["approx_tokens"])
    R["part2"] = out


# ------------------------------------------------------------------------------------------- Part 3
def part3():
    import random
    out = {}
    # default-allow namespace
    s = VersionedBlackboard()
    s.register_namespace_acl("nav/", {"architect", "data"})
    s.write_optimistic("launch/arm_reactor", True, 0, author_role="rogue_worker")
    h = HardenedBlackboard()
    h.register_namespace_acl("nav/", {"architect", "data"})
    try:
        h.write_optimistic("launch/arm_reactor", True, 0, author_role="rogue_worker")
        hv = "written"
    except PermissionError as e:
        hv = "DENIED (default-deny)"
    out["unregistered_namespace_write"] = {"starter": "written by role 'rogue_worker'", "hardened": hv}
    # lost update with 8 concurrent read-modify-write increments
    bb = HardenedBlackboard(default_allow=True)
    bb.write_optimistic("nav/counter", 0, 0)
    snapshots = [bb.read("nav/counter") for _ in range(8)]       # 8 workers read v1 at the same time
    naive_ok = 0
    for val, ver in snapshots:
        try:
            bb.write_optimistic("nav/counter", val + 1, ver)
            naive_ok += 1
        except ValueError:
            pass
    bb2 = HardenedBlackboard(default_allow=True)
    bb2.write_optimistic("nav/counter", 0, 0)
    for _ in range(8):
        bb2.update_with_retry("nav/counter", lambda v: v + 1, "data")
    out["eight_concurrent_increments"] = {"occ_without_retry_final": bb.read("nav/counter")[0], "succeeded": naive_ok,
                                          "with_retry_final": bb2.read("nav/counter")[0]}
    # tie votes
    tie = [AgentVote("A", +1, 0.7, 1.0), AgentVote("B", -1, 0.7, 1.0)]
    out["tie_vote"] = {"starter": DebateConsensusAggregator().aggregate_quorum(tie).weighted_verdict,
                       "hardened": SafeQuorum().aggregate_quorum(tie).weighted_verdict}
    # correlated Condorcet curves
    curves = {}
    for rho in (0.0, 0.3, 0.6, 0.9):
        curves[str(rho)] = [{"N": N, "P_maj": round(condorcet_correlated(N, 0.7, rho), 4)} for N in (1, 3, 5, 7, 11, 21, 51)]
    out["condorcet_correlated_p0.7"] = curves
    # measured vs declared rho: 5 clone agents, 200 rounds, shared-error model with true rho 0.8
    rng = random.Random(11)
    hist, truth = [], []
    for _ in range(200):
        t = rng.choice([+1, -1])
        shared_wrong = rng.random() > 0.7
        row = {}
        for a in range(5):
            wrong = shared_wrong if rng.random() < 0.8 else (rng.random() > 0.7)
            row[f"clone{a}"] = -t if wrong else t
        hist.append(row)
        truth.append(t)
    est = estimate_error_correlation(hist, truth)
    votes = [AgentVote(f"clone{a}", +1, 0.7, 0.9) for a in range(5)]
    out["measured_rho"] = {"true_copy_prob": 0.8, "estimated_error_correlation": est,
                           "starter_echo_flag_when_caller_passes_rho_0": DebateConsensusAggregator().aggregate_quorum(votes, 0.0).echo_chamber_warning,
                           "hardened_echo_flag_from_history": SafeQuorum().aggregate_quorum(votes, 0.0, hist, truth).echo_chamber_warning}
    # simulated accuracy: 5 clones vs 5 independents over 2000 rounds
    def sim(copy_prob, n=5, rounds=2000, seed=3):
        rr = random.Random(seed)
        ok = 0
        for _ in range(rounds):
            shared = rr.random() < 0.7
            correct = sum((shared if rr.random() < copy_prob else rr.random() < 0.7) for _ in range(n))
            ok += correct > n // 2
        return round(ok / rounds, 4)
    out["simulated_majority_accuracy_p0.7"] = {"5_independent": sim(0.0), "5_clones_rho0.8": sim(0.8),
                                               "single_agent": 0.7}
    R["part3"] = out
    log("[P3]", json.dumps({k: out[k] for k in ("unregistered_namespace_write", "eight_concurrent_increments", "tie_vote")}))
    log("[P3] Condorcet p=0.7, N=51: rho0", curves["0.0"][-1]["P_maj"], "| rho0.6", curves["0.6"][-1]["P_maj"],
        "| rho0.9", curves["0.9"][-1]["P_maj"])
    log("[P3] measured rho", est, "| echo flag starter/hardened:", out["measured_rho"]["starter_echo_flag_when_caller_passes_rho_0"],
        out["measured_rho"]["hardened_echo_flag_from_history"], "| sim", out["simulated_majority_accuracy_p0.7"])


# ------------------------------------------------------------------------------------------- Part 4
def part4():
    out = {}
    # long chain: recursion
    for n in (500, 5000, 50000):
        row = {"chain_length": n}
        for nm, cls in (("starter", WaitForGraphMonitor), ("hardened", IterativeWaitForMonitor)):
            m = cls()
            for i in range(n):
                m.add_wait_edge(f"A{i}", f"A{i + 1}")
            m.add_wait_edge(f"A{n}", "A0")
            t = time.perf_counter()
            try:
                c = m.detect_cycle()
                row[nm] = f"cycle of {len(c) - 1} edges in {1000 * (time.perf_counter() - t):.1f} ms"
            except RecursionError:
                row[nm] = "RecursionError (crash)"
        out.setdefault("long_chain", []).append(row)
        log(f"[P4] chain {n:6d}: starter {row['starter']:34s} hardened {row['hardened']}")
    # minimal-cycle claim
    m = WaitForGraphMonitor()
    for u, v in [("A", "B"), ("B", "C"), ("C", "A"), ("A", "C")]:
        m.add_wait_edge(u, v)
    h = IterativeWaitForMonitor()
    for u, v in [("A", "B"), ("B", "C"), ("C", "A"), ("A", "C")]:
        h.add_wait_edge(u, v)
    out["minimal_cycle"] = {"starter_detect_cycle": m.detect_cycle(), "true_shortest": h.shortest_cycle()}
    log("[P4] 'minimal' cycle: starter", out["minimal_cycle"]["starter_detect_cycle"], "shortest", out["minimal_cycle"]["true_shortest"])
    # two independent deadlocks
    def two():
        g = WaitForGraphMonitor()
        for u, v, p in [("A", "B", 9), ("B", "A", 2), ("X", "Y", 8), ("Y", "X", 3)]:
            g.add_wait_edge(u, v, p)
        return g
    g1 = two()
    r = SupervisorDeadlockArbiter.resolve_deadlock(g1)
    g2 = two()
    rs = resolve_all_deadlocks(g2)
    out["two_deadlocks"] = {"starter_post_cycle": r.post_resolution_cycle, "hardened_rounds": len(rs),
                            "hardened_remaining": g2.detect_cycle()}
    log("[P4] two deadlocks: starter leaves", r.post_resolution_cycle, "| hardened rounds", len(rs), "remaining", g2.detect_cycle())
    # MAD = 0
    readings = {"Alpha": -301.2, "Beta": -301.2, "Gamma": -301.2, "Delta": -301.0, "Rogue": 999.0}
    out["mad_zero"] = {"readings": readings,
                       "starter_quarantined": ByzantineSwarmFirewall().filter_byzantine_telemetry(readings)[1],
                       "hardened_quarantined": RobustByzantineFirewall().filter_byzantine_telemetry(readings)[1]}
    log("[P4] MAD=0 case: starter quarantines", out["mad_zero"]["starter_quarantined"], "| hardened",
        out["mad_zero"]["hardened_quarantined"])
    # 50 % breakdown
    half = {"A": -301.0, "B": -300.9, "R1": 999.0, "R2": 998.0, "R3": 999.5}
    out["majority_byzantine"] = {"readings": half,
                                 "hardened_quarantined": RobustByzantineFirewall().filter_byzantine_telemetry(half)[1],
                                 "note": "3 of 5 rogue: the median itself is rogue -> honest probes are quarantined. "
                                         "MAD has a 50 % breakdown point; needs n >= 2f + 1 honest sensors."}
    log("[P4] majority-rogue case quarantines", out["majority_byzantine"]["hardened_quarantined"], "(expected limit)")
    # budget overshoot
    s = ByzantineSwarmFirewall(max_swarm_tokens=10000)
    s.record_and_check_budget(9000)
    s.record_and_check_budget(4000)
    hh = RobustByzantineFirewall(max_swarm_tokens=10000)
    hh.reserve(9000)
    ok = hh.reserve(4000)
    out["budget"] = {"starter_spent_before_trip": s.cumulative_tokens, "hardened_spent": hh.cumulative_tokens,
                     "hardened_second_step_allowed": ok}
    log("[P4] budget 10k: starter spent", s.cumulative_tokens, "before tripping | hardened spent", hh.cumulative_tokens)
    R["part4"] = out


if __name__ == "__main__":
    sys.setrecursionlimit(1000)
    part1()
    part2()
    part3()
    part4()
    d = Path(__file__).resolve().parent / "results"
    d.mkdir(exist_ok=True)
    (d / "m11_experiments.json").write_text(json.dumps(R, indent=2, default=str))
    (d / "m11_experiments.txt").write_text("\n".join(LOG) + "\n")
    print("\nsaved results/m11_experiments.json")
