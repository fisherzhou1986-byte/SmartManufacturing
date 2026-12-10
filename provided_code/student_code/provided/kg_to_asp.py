"""RDF-to-ASP adapter translating digital-twin knowledge into ASP facts.

Keep the mappings consistent with the ontology, ASP rules, and identifier mapping
used to translate decisions back to simulator entities. The provided action adapter
expects ASP decisions in the form assign(Job,Machine).
"""

from __future__ import annotations

import re
from typing import Any

from rdflib import Graph, Namespace, RDF

EX = Namespace("https://example.org/krr-manufacturing#")


def asp_name(value: str) -> str:
    """Normalize an identifier to an ASP constant; keep entity names unique."""
    name = re.sub(r"[^a-zA-Z0-9_]", "_", value).lower()
    return name if not name[:1].isdigit() else f"id_{name}"


def local_name(resource: Any) -> str:
    return str(resource).rsplit("#", 1)[-1]


def graph_to_asp(graph: Graph) -> str:
    """Export machine capabilities, states, jobs, routes, and progress as ASP facts."""
    facts: set[str] = set()

    # 1. Inferred machine capabilities: capable(Machine, Operation).
    for machine, operation in graph.subject_objects(EX.canPerformOperation):
        m_name = asp_name(local_name(machine))
        op_name = asp_name(local_name(operation))
        facts.add(f"capable({m_name},{op_name}).")

    # 2. Machines and current machine states: machine(M), machine_state(M, State).
    for machine in graph.subjects(RDF.type, EX.Machine):
        m_name = asp_name(local_name(machine))
        facts.add(f"machine({m_name}).")
        for state in graph.objects(machine, EX.hasMachineState):
            s_name = asp_name(local_name(state))
            if s_name == "jobprocessing":
                s_name = "processing"
            facts.add(f"machine_state({m_name},{s_name}).")

    # 3. Production jobs, job states, and current assignments
    for job in graph.subjects(RDF.type, EX.ProductionJob):
        j_name = asp_name(local_name(job))
        facts.add(f"job({j_name}).")

        for state in graph.objects(job, EX.hasJobState):
            s_name = local_name(state).lower()
            if s_name == "jobprocessing":
                s_name = "processing"
            facts.add(f"job_state({j_name},{s_name}).")

        for assigned_machine in graph.objects(job, EX.assignedToMachine):
            m_name = asp_name(local_name(assigned_machine))
            facts.add(f"assigned_to({j_name},{m_name}).")

        # Ordered route steps: step_op(Job, StepIndex, Operation).
        for step in graph.objects(job, EX.hasStep):
            idx_val = graph.value(step, EX.stepIndex)
            op_val = graph.value(step, EX.stepOperation)
            if idx_val is not None and op_val is not None:
                step_idx = int(idx_val)
                op_name = asp_name(local_name(op_val))
                facts.add(f"step_op({j_name},{step_idx},{op_name}).")

        # Completed steps/operations: completed_step(Job, StepIndex) and completed_op(Job, Op).
        for comp_step in graph.objects(job, EX.completedStep):
            idx_val = graph.value(comp_step, EX.stepIndex)
            if idx_val is not None:
                facts.add(f"completed_step({j_name},{int(idx_val)}).")

        for comp_op in graph.objects(job, EX.completedOperation):
            facts.add(f"completed_op({j_name},{asp_name(local_name(comp_op))}).")

    return "\n".join(sorted(facts)) + "\n"