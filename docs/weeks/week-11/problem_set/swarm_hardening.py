"""
Squadron Shannon — Mission 11 hardening layer (SEC-11-M31).

The four instructor modules pass their own harnesses unchanged. While testing them we found
failure modes that the harnesses do not exercise. This file keeps every instructor class as-is
and adds hardened subclasses next to them (standard library only):

  Part 1  StrictStateGraph          concurrent OVERWRITE writes raise (LangGraph-style), order-free MAX_CONFIDENCE ties,
                                    unknown router targets fail loudly
  Part 2  HardenedScopingGate       recipient-declared input contracts, gate-side hop counting, sender authentication,
                                    payload-smuggling filter, stack-checked returns
  Part 3  HardenedBlackboard        default-deny namespaces + compare-and-swap retry helper
          SafeQuorum                ties fail safe (reject), echo chamber judged from *measured* error correlation
  Part 4  IterativeWaitForMonitor   iterative 3-colour DFS (no recursion limit), true shortest cycle, resolve-all loop
          RobustByzantineFirewall   MAD = 0 fallback + absolute tolerance, budget reserved *before* spending

Officers: Part 1-3 Ankit Kumar & Garima Swami; Part 4 Ankit Kumar, Garima Swami, Mansi Purohit & Harsh Soni.
"""

from __future__ import annotations

import itertools
import math
import statistics
from collections import deque
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from blackboard_debate_consensus import AgentVote, DebateConsensusAggregator, QuorumDecision, VersionedBlackboard
from deadlock_byzantine_sentinel import (BLACK, GRAY, WHITE, ByzantineSwarmFirewall, DeadlockResolution,
                                         WaitEdge, WaitForGraphMonitor)
from handoff_contract_protocol import ContextScopingGate, HandoffEnvelope, HandoffMode
from swarm_state_graph_architect import ExecutionReport, ReducerMode, SwarmStateGraph


# =============================================================================================== Part 1
class ConcurrentOverwriteError(RuntimeError):
    """Two parallel workers wrote different values to the same OVERWRITE channel in one super-step."""


class StrictStateGraph(SwarmStateGraph):
    """
    Same engine, three fixes:
    1. In a parallel super-step, two workers writing *different* values to an OVERWRITE channel is a
       lost update (the starter silently keeps whichever worker happens to be last). We raise instead,
       as LangGraph does (InvalidUpdateError) — the fix is to give that channel a reducer.
    2. MAX_CONFIDENCE ties are broken by the payload, not by worker order, so the result does not depend
       on which worker finished first.
    3. A conditional router that returns an unknown node name raises a clear error (starter: KeyError).
    """

    def apply_reduction(self, key: str, value: Any) -> None:
        if self.reducers.get(key) == ReducerMode.MAX_CONFIDENCE and isinstance(value, tuple) and len(value) == 2:
            best = self.state.get(key)
            if best is not None and float(value[0]) == float(best[0]):
                self.state[key] = min(best, value, key=lambda t: repr(t[1]))   # order-free tie-break
                return
        super().apply_reduction(key, value)

    def _check_overwrite_conflicts(self, deltas: List[Dict[str, Any]], source: str) -> None:
        for key in {k for d in deltas for k in d}:
            if self.reducers.get(key, ReducerMode.OVERWRITE) != ReducerMode.OVERWRITE:
                continue
            values = [repr(d[key]) for d in deltas if key in d]
            if len(set(values)) > 1:
                raise ConcurrentOverwriteError(
                    f"LOST_UPDATE: {len(values)} parallel workers after '{source}' wrote different values to "
                    f"OVERWRITE channel '{key}'. Declare a reducer (APPEND_LIST / MAX_CONFIDENCE) for it.")

    def execute_graph(self, entry_node: str, initial_state: Optional[Dict[str, Any]] = None) -> ExecutionReport:
        # Validate the topology before running anything.
        for src, grp in self.parallel_groups.items():
            for name in [src, *grp.workers, grp.gather_target]:
                if name not in self.nodes:
                    raise KeyError(f"UNKNOWN_NODE '{name}' in parallel group from '{src}'")
        # Wrap routers so a bad target fails with a clear message.
        for src, fn in list(self.conditional_routers.items()):
            def checked(state, _fn=fn, _src=src):
                nxt = _fn(state)
                if nxt is not None and nxt not in self.nodes:
                    raise KeyError(f"UNKNOWN_ROUTE: router after '{_src}' returned '{nxt}'")
                return nxt
            self.conditional_routers[src] = checked
        return self._execute_checked(entry_node, initial_state)

    def _execute_checked(self, entry_node: str, initial_state: Optional[Dict[str, Any]]) -> ExecutionReport:
        """The starter's execute_graph loop with the overwrite-conflict check inserted before the barrier merge."""
        self.state = dict(initial_state or {})
        visited: List[str] = []
        steps, total_tokens, seq_latency, crit_latency = 0, 0, 0.0, 0.0
        current: Optional[str] = entry_node
        while current is not None:
            steps += 1
            if steps > self.max_steps:
                raise RuntimeError(f"MAX_STEPS_EXCEEDED: Graph exceeded {self.max_steps} execution transitions.")
            node = self.nodes[current]
            visited.append(node.name)
            self.merge_delta(node.handler(dict(self.state)))
            total_tokens += node.input_tokens + node.output_tokens
            seq_latency += node.simulated_latency_ms
            crit_latency += node.simulated_latency_ms
            if current in self.parallel_groups:
                group = self.parallel_groups[current]
                snapshot = dict(self.state)
                deltas, lats = [], []
                for w in group.workers:
                    steps += 1
                    if steps > self.max_steps:
                        raise RuntimeError(f"MAX_STEPS_EXCEEDED during parallel group from '{current}'.")
                    wn = self.nodes[w]
                    visited.append(wn.name)
                    deltas.append(wn.handler(dict(snapshot)))
                    total_tokens += wn.input_tokens + wn.output_tokens
                    lats.append(wn.simulated_latency_ms)
                self._check_overwrite_conflicts(deltas, current)
                for d in deltas:
                    self.merge_delta(d)
                seq_latency += sum(lats)
                crit_latency += max(lats) if lats else 0.0
                current = group.gather_target
            elif current in self.conditional_routers:
                current = self.conditional_routers[current](self.state)
            else:
                current = self.edges.get(current)
        speedup = round(seq_latency / crit_latency, 4) if crit_latency > 0 else 1.0
        return ExecutionReport(visited, steps, total_tokens, round(seq_latency, 2), round(crit_latency, 2),
                               speedup, dict(self.state))


def distinct_outcomes_over_worker_orders(graph_factory: Callable[[], SwarmStateGraph], entry: str,
                                         keys: Sequence[str]) -> Tuple[int, int]:
    """Runs the graph once per permutation of every parallel group's worker list.
    Returns (number of distinct final values of `keys`, number of permutations tried)."""
    base = graph_factory()
    src, group = next(iter(base.parallel_groups.items()))
    seen, tried = set(), 0
    for perm in itertools.permutations(group.workers):
        g = graph_factory()
        g.parallel_groups[src].workers = list(perm)
        try:
            rep = g.execute_graph(entry)
            seen.add(tuple(repr(rep.final_state.get(k)) for k in keys))
        except ConcurrentOverwriteError:
            seen.add(("CONFLICT_RAISED",))
        tried += 1
    return len(seen), tried


# =============================================================================================== Part 2
class HandoffRejected(RuntimeError):
    pass


def approx_tokens(obj: Any) -> int:
    """~4 characters per token for English/JSON text (stdlib-only stand-in for a tokenizer)."""
    import json
    return math.ceil(len(json.dumps(obj, sort_keys=True, default=str)) / 4)


class HardenedScopingGate(ContextScopingGate):
    """
    The starter trusts the sender for everything: which keys to share, how many hops have happened,
    who it is, and what rides along in the payload. Here the gate decides:
      - recipients declare the context keys they accept (contract); the sender's whitelist is intersected with it
      - the gate counts hops itself (a sender that resets hop_count to 0 cannot loop forever)
      - only the currently active agent may hand off (no pointer hijacking by a bystander agent)
      - payload keys that name global-state keys outside the scope are stripped (payload smuggling)
      - a subroutine return must come from the agent that was called, back to the caller on top of the stack
    """

    def __init__(self, initial_agent: str = "AndromedaCoordinator", max_chain_hops: int = 5,
                 contracts: Optional[Dict[str, Set[str]]] = None):
        super().__init__(initial_agent)
        self.max_chain_hops = max_chain_hops
        self.contracts: Dict[str, Set[str]] = {k: set(v) for k, v in (contracts or {}).items()}
        self.chain_hops = 0
        self.rejections: List[str] = []

    def register_contract(self, agent: str, accepted_keys: Iterable[str]) -> None:
        self.contracts[agent] = set(accepted_keys)

    def new_user_turn(self) -> None:
        self.chain_hops = 0

    def _reject(self, msg: str) -> None:
        self.rejections.append(msg)
        raise HandoffRejected(msg)

    def process_handoff(self, global_state: Dict[str, Any], envelope: HandoffEnvelope) -> Dict[str, Any]:
        if envelope.sender != self.active_agent:
            self._reject(f"SENDER_NOT_ACTIVE: '{envelope.sender}' tried to hand off while '{self.active_agent}' is active")
        effective_hops = max(envelope.hop_count, self.chain_hops + 1)
        if effective_hops > min(envelope.max_hops, self.max_chain_hops):
            self._reject(f"HOP_LIMIT_EXCEEDED: gate counted {self.chain_hops + 1} hops "
                         f"(envelope claimed {envelope.hop_count}), limit {min(envelope.max_hops, self.max_chain_hops)}")
        allowed = list(envelope.allowed_context_keys)
        if envelope.recipient in self.contracts:
            allowed = [k for k in allowed if k in self.contracts[envelope.recipient]]
        smuggled = [k for k in envelope.payload if k in global_state and k not in allowed]
        clean_payload = {k: v for k, v in envelope.payload.items() if k not in smuggled}
        if smuggled:
            self.rejections.append(f"PAYLOAD_SMUGGLING stripped {smuggled} from {envelope.envelope_id}")
        safe_env = HandoffEnvelope(envelope.envelope_id, envelope.sender, envelope.recipient, envelope.mode,
                                   allowed, clean_payload, envelope.required_output_fields,
                                   envelope.hop_count, envelope.max_hops)
        self.chain_hops += 1
        return super().process_handoff(global_state, safe_env)

    def complete_subroutine_return(self, envelope: HandoffEnvelope, specialist_output: Dict[str, Any]) -> str:
        if envelope.mode == HandoffMode.SUBROUTINE_TOOL:
            if envelope.recipient != self.active_agent:
                self._reject(f"RETURN_FROM_WRONG_AGENT: '{envelope.recipient}' is not the active agent '{self.active_agent}'")
            if not self.caller_stack or self.caller_stack[-1] != envelope.sender:
                self._reject(f"STACK_MISMATCH: top of stack is {self.caller_stack[-1:]} not '{envelope.sender}'")
        return super().complete_subroutine_return(envelope, specialist_output)


# =============================================================================================== Part 3
class HardenedBlackboard(VersionedBlackboard):
    """Starter: keys outside every registered namespace are writable by any role (default-allow).
    Here unregistered keys are denied unless `default_allow=True`; plus a compare-and-swap retry helper."""

    def __init__(self, default_allow: bool = False):
        super().__init__()
        self.default_allow = default_allow
        self.conflicts_retried = 0

    def write_optimistic(self, key: str, value: Any, expected_version: int, author_role: str = "architect") -> int:
        if not self.default_allow and not any(key.startswith(p) for p in self.namespace_acl):
            raise PermissionError(f"ACL_DENIED: '{key}' is in no registered namespace (default-deny)")
        return super().write_optimistic(key, value, expected_version, author_role)

    def update_with_retry(self, key: str, fn: Callable[[Any], Any], author_role: str, max_retries: int = 5) -> int:
        """Read-modify-write that re-reads and retries on CONCURRENCY_CONFLICT instead of losing the update."""
        for _ in range(max_retries + 1):
            value, version = self.read(key)
            try:
                return self.write_optimistic(key, fn(value), version, author_role)
            except ValueError as exc:
                if "CONCURRENCY_CONFLICT" not in str(exc):
                    raise
                self.conflicts_retried += 1
        raise ValueError(f"CONCURRENCY_CONFLICT on '{key}' after {max_retries} retries")


def condorcet_correlated(N: int, p: float, rho: float) -> float:
    """Majority accuracy when, with probability rho, all N agents copy one shared answer (an echo of the same model),
    and otherwise vote independently:  P = rho * p + (1 - rho) * P_maj(N, p)."""
    return rho * p + (1.0 - rho) * DebateConsensusAggregator.compute_condorcet_probability(N, p)


def estimate_error_correlation(history: List[Dict[str, int]], truth: List[int]) -> float:
    """Mean pairwise Pearson correlation of agents' error indicators over past rounds
    (history[r][agent] = vote in round r, truth[r] = correct vote). 0 if undefined."""
    agents = sorted(history[0]) if history else []
    errs = {a: [1.0 if h[a] != t else 0.0 for h, t in zip(history, truth)] for a in agents}
    rhos = []
    for a, b in itertools.combinations(agents, 2):
        x, y = errs[a], errs[b]
        if statistics.pstdev(x) == 0 or statistics.pstdev(y) == 0:
            continue
        mx, my = statistics.fmean(x), statistics.fmean(y)
        cov = statistics.fmean([(u - mx) * (v - my) for u, v in zip(x, y)])
        rhos.append(cov / (statistics.pstdev(x) * statistics.pstdev(y)))
    return round(statistics.fmean(rhos), 4) if rhos else 0.0


class SafeQuorum(DebateConsensusAggregator):
    """Starter: a tied vote (raw sum 0 / margin 0) APPROVES the trajectory (>= 0 -> +1).
    For an irreversible manoeuvre a tie must fail safe. Also: rho can be measured from history
    instead of being whatever number the caller passes in."""

    def aggregate_quorum(self, votes: List[AgentVote], correlation_rho: float = 0.0,
                         history: Optional[List[Dict[str, int]]] = None,
                         truth: Optional[List[int]] = None) -> QuorumDecision:
        if history and truth:
            correlation_rho = max(correlation_rho, estimate_error_correlation(history, truth))
        d = super().aggregate_quorum(votes, correlation_rho)
        raw = sum(v.vote for v in votes)
        if raw == 0:
            d.unweighted_verdict = -1
        if d.weighted_margin == 0.0:
            d.weighted_verdict = -1
        return d


# =============================================================================================== Part 4
class IterativeWaitForMonitor(WaitForGraphMonitor):
    """
    Starter detect_cycle() is recursive: a delegation chain longer than Python's recursion limit (~1000)
    crashes with RecursionError instead of answering. It also returns the *first* cycle DFS meets, which is
    not always the shortest (the docstring says "minimal"). Here: iterative 3-colour DFS, a true shortest-cycle
    search, and a resolver that keeps pre-empting until the graph is acyclic.
    """

    def detect_cycle(self) -> List[str]:
        color = {n: WHITE for n in self.adj}
        for root in sorted(self.adj):
            if color[root] != WHITE:
                continue
            path: List[str] = [root]
            pos = {root: 0}
            color[root] = GRAY
            iters = [iter(self.adj.get(root, []))]
            while iters:
                edge = next(iters[-1], None)
                if edge is None:
                    done = path.pop()
                    pos.pop(done, None)
                    color[done] = BLACK
                    iters.pop()
                    continue
                v = edge.holder
                c = color.get(v, WHITE)
                if c == GRAY:
                    return path[pos[v]:] + [v]
                if c == WHITE:
                    color[v] = GRAY
                    pos[v] = len(path)
                    path.append(v)
                    iters.append(iter(self.adj.get(v, [])))
        return []

    def shortest_cycle(self) -> List[str]:
        """BFS from every vertex; the shortest closed walk back to the start is the shortest cycle. O(V*(V+E))."""
        best: List[str] = []
        for s in sorted(self.adj):
            parent: Dict[str, Optional[str]] = {s: None}
            q = deque([s])
            found = None
            while q and found is None:
                u = q.popleft()
                for e in self.adj.get(u, []):
                    if e.holder == s:
                        found = u
                        break
                    if e.holder not in parent:
                        parent[e.holder] = u
                        q.append(e.holder)
            if found is not None:
                cyc, x = [], found
                while x is not None:
                    cyc.append(x)
                    x = parent[x]
                cyc = cyc[::-1] + [s]
                if not best or len(cyc) < len(best):
                    best = cyc
        return best


def resolve_all_deadlocks(monitor: WaitForGraphMonitor, max_rounds: int = 100) -> List[DeadlockResolution]:
    """Starter's arbiter breaks ONE cycle and reports what remains. A swarm with two independent
    circular waits stays frozen. This loops: pre-empt the lowest-priority edge of each cycle until acyclic."""
    from deadlock_byzantine_sentinel import SupervisorDeadlockArbiter
    out: List[DeadlockResolution] = []
    for _ in range(max_rounds):
        r = SupervisorDeadlockArbiter.resolve_deadlock(monitor)
        if not r.detected_cycle:
            break
        out.append(r)
    return out


class RobustByzantineFirewall(ByzantineSwarmFirewall):
    """
    Starter: if more than half of the honest probes report the identical value, MAD = 0 and the code divides by
    1e-6 — any honest probe that differs by a rounding step gets quarantined. Here: MAD = 0 falls back to the
    mean absolute deviation (scaled by 1.2533 to match a normal sigma), and deviations under an absolute
    instrument tolerance are never quarantined. Token budget: reserve() refuses a step *before* it overspends.
    """

    def __init__(self, z_threshold: float = 3.5, max_swarm_tokens: int = 16000, abs_tolerance: float = 0.5):
        super().__init__(z_threshold, max_swarm_tokens)
        self.abs_tolerance = abs_tolerance

    def filter_byzantine_telemetry(self, readings: Dict[str, float]) -> Tuple[Dict[str, float], List[str]]:
        values = list(readings.values())
        med = statistics.median(values)
        mad = statistics.median([abs(v - med) for v in values])
        if mad == 0:
            mean_ad = statistics.fmean([abs(v - med) for v in values])
            mad = mean_ad / 1.2533 if mean_ad > 0 else 1e-6
        trusted, quarantined = {}, []
        for agent, val in readings.items():
            if abs(val - med) > self.abs_tolerance and self.check_z_score(val, med, mad):
                quarantined.append(agent)
            else:
                trusted[agent] = val
        return trusted, quarantined

    def reserve(self, step_tokens: int) -> bool:
        """True = allowed and booked; False = would exceed the budget, nothing booked."""
        if self.cumulative_tokens + step_tokens > self.max_swarm_tokens:
            return False
        self.cumulative_tokens += step_tokens
        return True
