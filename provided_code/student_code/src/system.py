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
    # Initial events include job creation and machine-state sensor readings.
    # observations() consumes events; step() returns the next batch.
    observations = simulator.observations()

    ticks_t = 0
    # 7. Repeat after every environmental change until complete or max_ticks.
    while not simulator.is_complete() and ticks_t < max_ticks  :
        try:
            # 1. Read simulator.snapshot() and observations.
            snapshot = simulator.snapshot()
            ticks_t  =snapshot.get("tick",0)
            print("Current tick:", ticks_t)
            print("Is complete:", simulator.is_complete())
            
            # 2. Update and reason over the RDF digital twin.
            twin.update(snapshot, observations)
            # 3. Run your SPARQL competency queries for evaluation/demonstration.
            for query_path in QUERIES.glob("*.rq"):
                query_result = twin.query_file(query_path)
                print("--- New Query ---")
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

        
            # 4. Translate the graph with twin.to_asp().
            asp_facts= twin.to_asp()
            # 5. Call reasoner.decide(...).
            result = reasoner.decide(asp_facts, twin)
            # 6. Send result.actions to simulator.step(...).
            events = simulator.step(result.actions)
            observations = events
        except Exception as error:
            print(f"Error at tick {ticks_t}: {error}")
            break
    


def main() -> None:
    """Read command-line options and invoke the control loop you implement."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scenario",
        type=Path,
        #default=ROOT / "simulator" / "scenarios" / "normal_flow.json",
        default=ROOT / "simulator" / "scenarios" / "machine_unavailable.json",
    )
    parser.add_argument("--max-ticks", type=int, default=60)
    args = parser.parse_args()
    print(run(args.scenario, args.max_ticks))


if __name__ == "__main__":
    main()
