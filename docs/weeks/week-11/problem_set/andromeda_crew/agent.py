"""
USSE Noosphere — Mission 11 Part 5 (Track A: Google ADK 2.x `adk web` Studio Showcase) — Squadron Shannon.

Based on the instructor's andromeda_crew/agent.py with three changes (see mission-11-doc.md, Section E):
  1. model: the instructor's "gemini-flash-latest" returns 404 NOT_FOUND on the Gemini API (December 2026),
     so the model comes from ADK_MODEL (default "gemini-3.5-flash-lite").
  2. a deterministic, non-LLM tool `swarm_safety_precheck` runs OUR Part 2 + Part 4 code (3-colour DFS deadlock
     check and Least-Context scoping) before any specialist is called — it shows up as its own step in the trace.
  3. the coordinator must call the precheck first, then AstrogationSpecialist, then SafetyCritic, and must not
     re-delegate in a circle (bounded: max 1 critic round).

Run from docs/weeks/week-11/problem_set/ after `pip install google-adk` and exporting GOOGLE_API_KEY:
    adk web          -> http://localhost:8000 -> select `andromeda_crew`
"""

import os
import sys
from pathlib import Path

from google.adk import Context, Event
from google.adk.agents import LlmAgent
from google.adk.tools import agent_tool
from google.adk.workflow import node

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # problem_set/ -> our station modules

from handoff_contract_protocol import HandoffEnvelope, HandoffMode  # noqa: E402
from swarm_hardening import HardenedScopingGate, IterativeWaitForMonitor  # noqa: E402

MODEL = os.environ.get("ADK_MODEL", "gemini-3.5-flash-lite")

SHIP_STATE = {
    "sector_id": "SEC-11-M31",
    "p1_ephemeris": {"ra": "00h42m44.3s", "dec": "+41d16m09s", "vel_kms": -301.0},
    "p2_ephemeris": {"offset_pc": 1.5, "note": "P2 hosts M31* (1.4e8 solar masses)"},
    "full_chat_history": ["turn_" + str(i) + "_" + ("x" * 120) for i in range(12)],
    "raw_sensor_dump": "NOISE_" * 200,
    "unrelated_crew_logs": ["galley inventory", "hydroponics cycle 44"],
}


def swarm_safety_precheck(delegation_plan: list[str]) -> dict:
    """Deterministic pre-dispatch check (no LLM). Give the planned delegation order as agent names, e.g.
    ["AndromedaNexusCoordinator", "AstrogationSpecialist", "SafetyCritic"]. Returns whether the plan contains a
    circular wait (3-colour DFS) and the least-context state each specialist may see."""
    mon = IterativeWaitForMonitor()
    for a, b in zip(delegation_plan, delegation_plan[1:]):
        mon.add_wait_edge(a, b)
    cycle = mon.detect_cycle()
    gate = HardenedScopingGate("AndromedaNexusCoordinator", contracts={
        "AstrogationSpecialist": {"sector_id", "p1_ephemeris", "p2_ephemeris"},
        "SafetyCritic": {"sector_id", "p2_ephemeris"},
    })
    scoped = {}
    for k, spec in enumerate(["AstrogationSpecialist", "SafetyCritic"]):
        env = HandoffEnvelope(f"ENV-{k + 1}", "AndromedaNexusCoordinator", spec, HandoffMode.SUBROUTINE_TOOL,
                              list(SHIP_STATE), {"objective": "P1/P2 clearance"}, [], 1, 5)
        ctx = gate.process_handoff(SHIP_STATE, env)
        scoped[spec] = {"keys": sorted(k2 for k2 in ctx if not k2.startswith("_")),
                        "context_reduction_pct": gate.audit_log[-1].token_reduction_pct}
        gate.complete_subroutine_return(env, {})
    return {"deadlock_free": not cycle, "cycle": cycle, "least_context_scopes": scoped,
            "verdict": "DISPATCH_OK" if not cycle else "BLOCKED_CIRCULAR_WAIT"}


astrogation_specialist = LlmAgent(
    name="AstrogationSpecialist",
    model=MODEL,
    description="Computes relativistic P1/P2 double-nucleus orbital clearance vectors in SEC-11-M31.",
    instruction=(
        "You are the USSE Noosphere Astrogation Specialist at Sector SEC-11-M31 (Andromeda Core). "
        "Propose ONE safe orbital vector around M31* referencing both nuclei P1 and P2. Answer in at most 6 lines "
        "and include velocity_kms, inclination_deg and clearance_ly as explicit numbers."
    ),
)

safety_critic = LlmAgent(
    name="SafetyCritic",
    model=MODEL,
    description="Audits candidate orbital plans for M31* tidal shear and circular delegation hazards.",
    instruction=(
        "You are the USSE Noosphere Safety Critic. Audit the proposed orbital plan for tidal shear around M31* "
        "(1.4e8 solar masses), verify both P1 and P2 clearance margins, and return APPROVED or REJECTED with at "
        "most 4 lines of reasons. Do not delegate further."
    ),
)


@node(name="deterministic_telemetry_gate")
async def verify_orbital_bounds(ctx: Context, draft_plan: str) -> dict:
    """Deterministic non-LLM check interleaved inside an ADK 2.0 Dynamic Workflow (instructor code)."""
    missing = [kw for kw in ("P1", "P2") if kw not in str(draft_plan)]
    return {"findings": "" if not missing else f"Missing double-nucleus reference(s): {missing}"}


@node(rerun_on_resume=True)
async def andromeda_dynamic_workflow(ctx: Context, mission_query: str):
    """Bounded dynamic verification loop (instructor code; not wired to root_agent, see doc Section E)."""
    draft = await ctx.run_node(astrogation_specialist, mission_query)
    gate = await ctx.run_node(verify_orbital_bounds, draft)
    rounds = 0
    while gate["findings"] and rounds < 3:
        rounds += 1
        yield Event(state={"draft_plan": draft, "lint_findings": gate["findings"], "round": rounds})
        draft = await ctx.run_node(safety_critic, {"draft_plan": draft, "lint_findings": gate["findings"]})
        gate = await ctx.run_node(verify_orbital_bounds, draft)
    yield Event(output=draft)


root_agent = LlmAgent(
    name="AndromedaNexusCoordinator",
    model=MODEL,
    description="Root Fleet Coordinator for USSE Noosphere Subsystem 11 (SEC-11-M31).",
    instruction=(
        "Coordinate Andromeda M31 double-nucleus navigation in exactly this order:\n"
        "1. Call swarm_safety_precheck with delegation_plan "
        "['AndromedaNexusCoordinator', 'AstrogationSpecialist', 'SafetyCritic']. If the verdict is not DISPATCH_OK, stop.\n"
        "2. Call AstrogationSpecialist once to draft a P1/P2 trajectory.\n"
        "3. Call SafetyCritic once with that draft.\n"
        "4. Issue the final bridge clearance in at most 5 lines, quoting the specialist's numbers and the critic's verdict. "
        "Never call a specialist more than once."
    ),
    tools=[
        swarm_safety_precheck,
        agent_tool.AgentTool(agent=astrogation_specialist),
        agent_tool.AgentTool(agent=safety_critic),
    ],
)
