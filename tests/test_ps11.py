"""Mission 11 tests (run from the repo root: python -m pytest -q). Standard library + pytest only."""

import subprocess
import sys
from pathlib import Path

import pytest

PS = Path(__file__).resolve().parents[1] / "docs" / "weeks" / "week-11" / "problem_set"
sys.path.insert(0, str(PS))

from blackboard_debate_consensus import AgentVote, DebateConsensusAggregator  # noqa: E402
from deadlock_byzantine_sentinel import ByzantineSwarmFirewall, WaitForGraphMonitor  # noqa: E402
from handoff_contract_protocol import ContextScopingGate, HandoffEnvelope, HandoffMode  # noqa: E402
from swarm_hardening import (ConcurrentOverwriteError, HandoffRejected, HardenedBlackboard,  # noqa: E402
                             HardenedScopingGate, IterativeWaitForMonitor, RobustByzantineFirewall, SafeQuorum,
                             StrictStateGraph, condorcet_correlated, resolve_all_deadlocks)
from swarm_state_graph_architect import AgentNode, ReducerMode, SwarmStateGraph  # noqa: E402

STATE = {"sector_id": "SEC-11-M31", "p1": {"v": -301.0}, "history": ["x" * 200] * 10, "medical": {"cmdr": "secret"}}


@pytest.mark.parametrize("module", ["swarm_state_graph_architect.py", "handoff_contract_protocol.py",
                                    "blackboard_debate_consensus.py", "deadlock_byzantine_sentinel.py"])
def test_instructor_harness_passes_unchanged(module):
    r = subprocess.run([sys.executable, module], cwd=PS, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-1500:]
    assert "[PASS]" in r.stdout


# ------------------------------------------------------------------ Part 1
def _graph(cls):
    g = cls()
    g.set_reducer("findings", ReducerMode.APPEND_LIST)
    g.add_node(AgentNode("C", lambda s: {}, 100))
    g.add_node(AgentNode("A", lambda s: {"findings": "a", "status": "A"}, 200))
    g.add_node(AgentNode("B", lambda s: {"findings": "b", "status": "B"}, 300))
    g.add_node(AgentNode("S", lambda s: {}, 100))
    g.add_parallel_group("C", ["A", "B"], "S")
    return g


def test_parallel_overwrite_is_a_lost_update():
    assert _graph(SwarmStateGraph).execute_graph("C").final_state["status"] == "B"   # starter: silent last-writer-wins
    with pytest.raises(ConcurrentOverwriteError):
        _graph(StrictStateGraph).execute_graph("C")


def test_strict_graph_keeps_starter_semantics_when_channels_have_reducers():
    g = _graph(StrictStateGraph)
    g.set_reducer("status", ReducerMode.APPEND_LIST)
    rep = g.execute_graph("C")
    assert rep.final_state["findings"] == ["a", "b"] and rep.amdahl_speedup == round(700 / 500, 4)


def test_max_confidence_tie_is_order_independent():
    finals = set()
    for order in (["A", "B"], ["B", "A"]):
        g = StrictStateGraph()
        g.set_reducer("best", ReducerMode.MAX_CONFIDENCE)
        g.add_node(AgentNode("C", lambda s: {}, 1))
        g.add_node(AgentNode("A", lambda s: {"best": (0.9, "VEC-A")}, 1))
        g.add_node(AgentNode("B", lambda s: {"best": (0.9, "VEC-B")}, 1))
        g.add_node(AgentNode("S", lambda s: {}, 1))
        g.add_parallel_group("C", order, "S")
        finals.add(g.execute_graph("C").final_state["best"])
    assert finals == {(0.9, "VEC-A")}


# ------------------------------------------------------------------ Part 2
def _env(eid, s, r, keys, mode=HandoffMode.PEER_TRANSFER, payload=None, hop=1):
    return HandoffEnvelope(eid, s, r, mode, keys, payload or {}, [], hop, 5)


def test_recipient_contract_limits_oversharing():
    g = HardenedScopingGate("Coord", contracts={"Critic": {"sector_id"}})
    sc = g.process_handoff(STATE, _env("E", "Coord", "Critic", list(STATE)))
    assert set(sc) == {"sector_id", "_handoff_payload"}
    assert "medical" in ContextScopingGate("Coord").process_handoff(STATE, _env("E", "Coord", "Critic", list(STATE)))


def test_gate_counts_hops_itself():
    g = HardenedScopingGate("A", max_chain_hops=5)
    with pytest.raises(HandoffRejected, match="HOP_LIMIT"):
        for i in range(10):
            a, b = ("A", "B") if i % 2 == 0 else ("B", "A")
            g.process_handoff(STATE, _env(f"L{i}", a, b, ["sector_id"], hop=0))
    assert g.chain_hops == 5


def test_only_active_agent_may_hand_off_and_return():
    g = HardenedScopingGate("Coord")
    with pytest.raises(HandoffRejected, match="SENDER_NOT_ACTIVE"):
        g.process_handoff(STATE, _env("H", "Rogue", "Rogue", ["sector_id"]))
    call = _env("C1", "Coord", "Astro", ["sector_id"], HandoffMode.SUBROUTINE_TOOL)
    g.process_handoff(STATE, call)
    with pytest.raises(HandoffRejected, match="RETURN_FROM_WRONG_AGENT"):
        g.complete_subroutine_return(_env("C2", "Coord", "Critic", [], HandoffMode.SUBROUTINE_TOOL), {})
    assert g.complete_subroutine_return(call, {}) == "Coord"


def test_payload_smuggling_is_stripped():
    g = HardenedScopingGate("Coord")
    sc = g.process_handoff(STATE, _env("S", "Coord", "Critic", ["sector_id"], payload={"medical": STATE["medical"], "goal": 1}))
    assert sc["_handoff_payload"] == {"goal": 1}


# ------------------------------------------------------------------ Part 3
def test_default_deny_and_retry_prevent_lost_updates():
    bb = HardenedBlackboard()
    bb.register_namespace_acl("nav/", {"data"})
    with pytest.raises(PermissionError):
        bb.write_optimistic("launch/arm", True, 0, "rogue")
    bb.write_optimistic("nav/n", 0, 0, "data")
    for _ in range(8):
        bb.update_with_retry("nav/n", lambda v: v + 1, "data")
    assert bb.read("nav/n") == (8, 9)


def test_tie_fails_safe_and_echo_needs_no_caller_rho():
    tie = [AgentVote("A", 1, 0.7, 1.0), AgentVote("B", -1, 0.7, 1.0)]
    assert DebateConsensusAggregator().aggregate_quorum(tie).weighted_verdict == 1     # starter approves a tie
    assert SafeQuorum().aggregate_quorum(tie).weighted_verdict == -1
    hist = [{"a": t, "b": t} for t in (1, -1, 1, -1)] + [{"a": -t, "b": -t} for t in (1, -1)]
    truth = [1, -1, 1, -1, 1, -1]
    votes = [AgentVote("a", 1, 0.7, 1.0), AgentVote("b", 1, 0.7, 1.0)]
    assert SafeQuorum().aggregate_quorum(votes, 0.0, hist, truth).echo_chamber_warning


def test_correlation_destroys_condorcet_gain():
    assert condorcet_correlated(51, 0.7, 0.0) > 0.99
    assert abs(condorcet_correlated(51, 0.7, 1.0) - 0.7) < 1e-9


# ------------------------------------------------------------------ Part 4
def test_iterative_dfs_survives_long_chains():
    for cls, ok in ((WaitForGraphMonitor, False), (IterativeWaitForMonitor, True)):
        m = cls()
        for i in range(3000):
            m.add_wait_edge(f"A{i}", f"A{i + 1}")
        m.add_wait_edge("A3000", "A0")
        try:
            assert len(m.detect_cycle()) == 3002
            assert ok
        except RecursionError:
            assert not ok


def test_iterative_dfs_matches_starter_on_harness_graphs():
    for edges, expect in ([("R", "A"), ("R", "B"), ("A", "M"), ("B", "M")], []),:
        m = IterativeWaitForMonitor()
        for u, v in edges:
            m.add_wait_edge(u, v)
        assert m.detect_cycle() == expect


def test_shortest_cycle_and_resolve_all():
    m = IterativeWaitForMonitor()
    for u, v in [("A", "B"), ("B", "C"), ("C", "A"), ("A", "C")]:
        m.add_wait_edge(u, v)
    assert len(m.shortest_cycle()) == 3
    g = WaitForGraphMonitor()
    for u, v, p in [("A", "B", 9), ("B", "A", 2), ("X", "Y", 8), ("Y", "X", 3)]:
        g.add_wait_edge(u, v, p)
    assert len(resolve_all_deadlocks(g)) == 2 and g.detect_cycle() == []


def test_mad_zero_does_not_quarantine_honest_probe():
    r = {"a": -301.2, "b": -301.2, "c": -301.2, "d": -301.0, "rogue": 999.0}
    assert "d" in ByzantineSwarmFirewall().filter_byzantine_telemetry(r)[1]
    assert RobustByzantineFirewall().filter_byzantine_telemetry(r)[1] == ["rogue"]


def test_budget_is_reserved_before_spending():
    f = RobustByzantineFirewall(max_swarm_tokens=10000)
    assert f.reserve(9000) and not f.reserve(4000) and f.cumulative_tokens == 9000
