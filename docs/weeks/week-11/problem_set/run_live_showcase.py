"""
Part 5 (Track A) — runs the ADK crew headless with the same prompt we used in `adk web` and saves the full
event trace to results/05_adk_live_trace.json (who called whom, tool arguments, tool results, final answer,
token usage). Needs GOOGLE_API_KEY in the environment (never committed).

    python run_live_showcase.py
"""

import asyncio
import json
import time
from pathlib import Path

from google.adk.runners import InMemoryRunner
from google.genai import types

from andromeda_crew.agent import MODEL, root_agent

PROMPT = ("Compute and safety-audit a relativistic clearance trajectory between Andromeda nuclei P1 and P2 "
          "around M31* for the USSE Noosphere (Sector SEC-11-M31).")
OUT = Path(__file__).resolve().parent / "results" / "05_adk_live_trace.json"


async def main(save: bool = True) -> dict:
    runner = InMemoryRunner(agent=root_agent, app_name="andromeda_crew")
    session = await runner.session_service.create_session(app_name="andromeda_crew", user_id="squadron-shannon")
    msg = types.Content(role="user", parts=[types.Part(text=PROMPT)])
    steps, t0, final = [], time.time(), ""
    usage = {"prompt_tokens": 0, "output_tokens": 0}
    async for ev in runner.run_async(user_id="squadron-shannon", session_id=session.id, new_message=msg):
        um = getattr(ev, "usage_metadata", None)
        if um:
            usage["prompt_tokens"] += um.prompt_token_count or 0
            usage["output_tokens"] += um.candidates_token_count or 0
        for part in (ev.content.parts if ev.content and ev.content.parts else []):
            rec = {"t_s": round(time.time() - t0, 2), "author": ev.author}
            if part.function_call:
                rec.update(kind="tool_call", tool=part.function_call.name, args=dict(part.function_call.args or {}))
            elif part.function_response:
                rec.update(kind="tool_result", tool=part.function_response.name,
                           result=part.function_response.response)
            elif part.text:
                rec.update(kind="text", text=part.text.strip())
                if ev.author == root_agent.name and ev.is_final_response():
                    final = part.text.strip()
            else:
                continue
            steps.append(rec)
            print(f"[{rec['t_s']:6.2f}s] {ev.author:28s} {rec['kind']:11s} {rec.get('tool', '')}")
    order = [s["tool"] for s in steps if s["kind"] == "tool_call"]
    out = {"model": MODEL, "prompt": PROMPT, "wall_clock_s": round(time.time() - t0, 2), "tool_call_order": order,
           "usage": usage, "final_answer": final, "steps": steps,
           "checks": {"precheck_first": bool(order) and order[0] == "swarm_safety_precheck",
                      "each_specialist_once": order.count("AstrogationSpecialist") == 1 and order.count("SafetyCritic") == 1,
                      "final_mentions_P1_and_P2": "P1" in final and "P2" in final}}
    if save:
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text(json.dumps(out, indent=2, default=str))
    print("\ncall order:", order, "\nchecks:", out["checks"], "\nusage:", usage, "\n\nFINAL:\n" + final)
    return out


async def repeat(n: int) -> None:
    """Same prompt n times: does the swarm reach the same verdict? (results/05_adk_repeat.json)"""
    import re
    runs = []
    failures = 0
    for i in range(n):
        o = None
        for attempt in range(4):
            try:
                o = await main(save=False)
                break
            except Exception as exc:              # Gemini free tier: 503 "high demand" happens; back off and retry
                failures += 1
                print("retry after", type(exc).__name__, str(exc)[:80])
                await asyncio.sleep(15 * (attempt + 1))
        if o is None:
            continue
        critic = " ".join(str(s.get("result", "")) for s in o["steps"] if s.get("tool") == "SafetyCritic" and s["kind"] == "tool_result")
        verdict = "APPROVED" if re.search(r"APPROVED", o["final_answer"], re.I) and not re.search(r"REJECT|DENIED", o["final_answer"], re.I) else "REJECTED"
        runs.append({"run": i + 1, "verdict": verdict, "order": o["tool_call_order"], "checks": o["checks"],
                     "critic_claims_circular_hazard": bool(re.search(r"circular|recurs|loop", critic, re.I) and re.search(r"detect|hazard|risk", critic, re.I)),
                     "tokens": o["usage"], "wall_clock_s": o["wall_clock_s"], "final_answer": o["final_answer"]})
    summary = {"model": MODEL, "api_errors_retried": failures, "runs": runs, "approved": sum(r["verdict"] == "APPROVED" for r in runs), "n": n}
    (OUT.parent / "05_adk_repeat.json").write_text(json.dumps(summary, indent=2))
    print("\nverdicts:", [r["verdict"] for r in runs])


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "--repeat":
        asyncio.run(repeat(int(sys.argv[2])))
    else:
        asyncio.run(main())
