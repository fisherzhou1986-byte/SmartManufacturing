"""Partial RDF-to-ASP adapter provided as a starting point.

Complete this file to match your ontology and ASP design.
Only capability export is demonstrated; you may modify that example too.

The vocabulary and input fact predicates below are defaults, not requirements.

Keep the mappings consistent with the ontology, ASP rules, and identifier mapping used to translate decisions back to simulator entities. The provided action adapter expects ASP decisions in the form assign(Job,Machine).
"""

from __future__ import annotations

import re
from typing import Any

from rdflib import Graph, Namespace, RDF

# Change this namespace if your ontology uses a different base IRI.
EX = Namespace("https://example.org/krr-manufacturing#")


def asp_name(value: str) -> str:
    """Normalize an identifier to an ASP constant; keep entity names unique."""
    name = re.sub(r"[^a-zA-Z0-9_]", "_", value).lower()
    return name if not name[:1].isdigit() else f"id_{name}"


def local_name(resource: Any) -> str:
    # Default ontology IRIs use fragment names, such as ...#M1.
    # Adapt this extraction if your ontology uses another IRI structure.
    return str(resource).rsplit("#", 1)[-1]


def graph_to_asp(graph: Graph) -> str:
    """Export example capability facts; complete the remaining mappings."""
    facts: set[str] = set()
    # Example: export capability links from the OWL-expanded graph.
    # Adapt the namespace, property, and ASP predicate to your own design.
    for machine, operation in graph.subject_objects(EX.canPerformOperation):
        machine_name = asp_name(local_name(machine))
        operation_name = asp_name(local_name(operation))
        facts.add(f"capable({machine_name},{operation_name}).")

    for job, step in graph.subject_objects(EX.hasStep):
        job_name = asp_name(local_name(job))
        step_name = asp_name(local_name(step))
        facts.add(f"job_step({job_name},{step_name}).")

    for job, product in graph.subject_objects(EX.producesProductType):
        job_name = asp_name(local_name(job))
        product_name = asp_name(local_name(product))
        facts.add(f"production_job({job_name},{product_name}).")

    for job, operation in graph.subject_objects(EX.requiresOperation):
        job_name = asp_name(local_name(job))
        operation_name = asp_name(local_name(operation))
        facts.add(f"job_operation({job_name},{operation_name}).")

    for step, operation in graph.subject_objects(EX.stepOperation):
        step_name = asp_name(local_name(step))
        operation_name = asp_name(local_name(operation))
        facts.add(f"step_operation({step_name},{operation_name}).")

    for job, state in graph.subject_objects(EX.hasJobState):
        job_name = asp_name(local_name(job))
        state_name = asp_name(local_name(state))
        facts.add(f"job_state({job_name},{state_name}).")

    for machine, state in graph.subject_objects(EX.hasMachineState):
        machine_name = asp_name(local_name(machine))
        state_name = asp_name(local_name(state))
        facts.add(f"machine_state({machine_name},{state_name}).")

    for product, operation in graph.subject_objects(EX.requiresOperation):
        product_name = asp_name(local_name(product))
        operation_name = asp_name(local_name(operation))
        facts.add(f"product_operation({product_name},{operation_name}).")

    for job, operation in graph.subject_objects(EX.completedOperation):
        job_name = asp_name(local_name(job))
        operation_name = asp_name(local_name(operation))
        facts.add(f"completed_operation({job_name},{operation_name}).")

    for job, step in graph.subject_objects(EX.completedStep):
        job_name = asp_name(local_name(job))
        step_name = asp_name(local_name(step))
        facts.add(f"completed_step({job_name},{step_name}).")

    for prev_step, step in graph.subject_objects(EX.precedesStep):
        prev_step_name = asp_name(local_name(prev_step))
        step_name = asp_name(local_name(step))
        facts.add(f"precedes_step({prev_step_name},{step_name}).")

    for subject, obj in graph.subject_objects(RDF.type):
        if obj == EX.ProductionJob:
            job_name = asp_name(local_name(subject))
            facts.add(f"job({job_name}).")

    for subject, obj in graph.subject_objects(RDF.type):
            if obj == EX.Machine:
                machine_name = asp_name(local_name(subject))
                facts.add(f"machine({machine_name}).")

    for job, machine in graph.subject_objects(EX.assignedToMachine):
        if machine != None:
            job_name = asp_name(local_name(job))
            machine_name = asp_name(local_name(machine))
            facts.add(f"assigned_to({job_name},{machine_name}).")
            


    return "\n".join(sorted(facts)) + "\n"
