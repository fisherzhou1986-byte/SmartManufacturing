"""Implement your observe-represent-reason-decide-act loop."""

from __future__ import annotations

import argparse
from pathlib import Path

from simulator.simulator import ManufacturingSimulator
from student_code.src.asp_reasoner import AspReasoner
from student_code.src.digital_twin import DigitalTwin

ROOT = Path(__file__).resolve().parents[2]
STUDENT_CODE = ROOT / "student_code"
QUERIES = STUDENT_CODE / "queries"


def run(scenario: Path, max_ticks: int = 60) -> dict:
    simulator = ManufacturingSimulator.from_file(scenario)
    twin = DigitalTwin(STUDENT_CODE / "ontology" / "manufacturing.ttl")
    reasoner = AspReasoner(STUDENT_CODE / "asp" / "decision.lp")

    # Initial observations
    observations = simulator.observations()

    query_files = sorted(QUERIES.glob("*.rq"))

    ticks_t = 0

    # Repeat until complete or max_ticks
    while not simulator.is_complete() and ticks_t < max_ticks:
        try:
            # 1. Observe
            snapshot = simulator.snapshot()
            current_tick = snapshot.get("tick", 0)

            print("Current simulator tick:", current_tick)
            print("Current run tick:", ticks_t)
            print("Is complete:", simulator.is_complete())

            # 2. Represent: update RDF digital twin
            twin.update(snapshot, observations)

            # 3. Run SPARQL competency queries
            for query_path in query_files:
                query_result = twin.query_file(query_path)

                print(f"--- {query_path.stem} ---")

                for x in query_result:
                    if "job" in x and "state" in x:
                        job_name = x.get("job", "").split("#")[-1]
                        state_name = x.get("state", "").split("#")[-1]

                        machine_name = x.get("machine")
                        if machine_name is not None:
                            machine_name = machine_name.split("#")[-1]

                        completed_operation = x.get("completedOp")
                        if completed_operation is not None:
                            completed_operation = completed_operation.split("#")[-1]

                        print(
                            f"job: {job_name}, "
                            f"state: {state_name}, "
                            f"machine: {machine_name}, "
                            f"completed operation: {completed_operation}"
                        )

                    elif "machine" in x and "state" in x:
                        machine_name = x.get("machine", "").split("#")[-1]
                        state_name = x.get("state", "").split("#")[-1]

                        print(f"machine: {machine_name}, state: {state_name}")

            # 4. Translate RDF graph into ASP facts
            asp_facts = twin.to_asp()

            # 5. Reason and decide
            result = reasoner.decide(asp_facts, twin)

            # 6. Act and collect next observations
            observations = simulator.step(result.actions)

            ticks_t += 1

        except Exception as error:
            print(f"Error at tick {ticks_t}: {error}")
            raise

    # Final results
    final_snapshot = simulator.snapshot()

    latest_query_results = {
        q_path.stem: twin.query_file(q_path)
        for q_path in query_files
    }

    return {
        "scenario": str(scenario),
        "ticks_executed": ticks_t,
        "complete": simulator.is_complete(),
        "final_tick": simulator.tick,
        "jobs": final_snapshot.get("jobs", {}),
        "query_results": latest_query_results,
        "machines": final_snapshot.get("machines", {}),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument(
        "--scenario",
        type=Path,
        #default=ROOT / "simulator" / "scenarios" / "machine_unavailable.json",
        default=ROOT / "simulator" / "scenarios" / "normal_flow.json",
    )

    parser.add_argument("--max-ticks", type=int, default=60)

    args = parser.parse_args()

    print(run(args.scenario, args.max_ticks))


if __name__ == "__main__":
    main()