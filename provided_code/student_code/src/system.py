"""Implement your observe-represent-reason-decide-act loop."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from simulator.simulator import ManufacturingSimulator
from student_code.src.asp_reasoner import AspReasoner
from student_code.src.digital_twin import DigitalTwin

ROOT = Path(__file__).resolve().parents[2]
STUDENT_CODE = ROOT / "student_code"


def run(scenario: Path, max_ticks: int = 60) -> dict[str, Any]:
    simulator = ManufacturingSimulator.from_file(scenario)
    twin = DigitalTwin(STUDENT_CODE / "ontology" / "manufacturing.ttl")
    reasoner = AspReasoner(STUDENT_CODE / "asp" / "decision.lp")

    queries_dir = STUDENT_CODE / "queries"
    query_files = sorted(queries_dir.glob("*.rq"))

    # Initial events include job creation and machine-state sensor readings.
    # observations() consumes events; step() returns the next batch.
    observations = simulator.observations()
    ticks_executed = 0
    last_actions: list[dict[str, str]] = []
    latest_query_results: dict[str, list[dict[str, str]]] = {}

    while ticks_executed < max_ticks and not simulator.is_complete():
        # 1. Read current snapshot and observations
        snapshot = simulator.snapshot()

        # 2. Update and reason over the RDF digital twin
        twin.update(snapshot, observations)

        # 3. Run SPARQL competency queries over the reasoned graph
        latest_query_results = {
            q_path.stem: twin.query_file(q_path)
            for q_path in query_files
        }

        # 4. Translate RDF knowledge graph into ASP facts
        asp_facts = twin.to_asp()

        # 5. Solve for job-to-machine assignments via ASP
        result = reasoner.decide(asp_facts, twin)
        last_actions = result.actions

        # 6. Act on the simulator and collect next observations
        observations = simulator.step(last_actions)
        ticks_executed += 1

    final_snapshot = simulator.snapshot()
    return {
        "scenario": str(scenario),
        "ticks_executed": ticks_executed,
        "complete": simulator.is_complete(),
        "final_tick": simulator.tick,
        "last_actions": last_actions,
        "query_results": latest_query_results,
        "jobs": final_snapshot.get("jobs", {}),
        "machines": final_snapshot.get("machines", {}),
    }


def main() -> None:
    """Read command-line options and invoke the control loop you implement."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scenario",
        type=Path,
        default=ROOT / "simulator" / "scenarios" / "normal_flow.json",
    )
    parser.add_argument("--max-ticks", type=int, default=60)
    args = parser.parse_args()
    print(run(args.scenario, args.max_ticks))


if __name__ == "__main__":
    main()