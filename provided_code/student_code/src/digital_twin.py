"""Implement your RDF digital twin here."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from rdflib import Graph, Literal, Namespace, RDF, XSD, RDFS, OWL


from student_code.provided.kg_to_asp import asp_name, graph_to_asp
from student_code.provided.owl_reasoner import run_owl_reasoner

EX = Namespace("https://example.org/krr-manufacturing#")

MACHINE_STATE_INDIVIDUALS = {
    "Idle": EX.Idle,
    "Processing": EX.Processing,
    "Unavailable": EX.Unavailable,
}

JOB_STATE_INDIVIDUALS = {
    "Waiting": EX.Waiting,
    "Processing": EX.JobProcessing,
    "Completed": EX.Completed,
}

OPERATION_INDIVIDUALS = {
    "Drilling": EX.Drilling,
    "Milling": EX.Milling,
    "Assembly": EX.Assembly,
    "Inspection": EX.Inspection,
}

PRODUCT_TYPE_CLASSES = {
    "ProductA": EX.ProductA,
    "ProductB": EX.ProductB,
    "ProductC": EX.ProductC,
}


class DigitalTwin:
    def __init__(self, ontology_path: Path) -> None:
        self.ontology_path = ontology_path
        # This graph is the semantic view used by queries and ASP export.
        self.graph = Graph()
        self.observation_counter = 0
        # Map normalized ASP names back to exact simulator IDs (e.g. joba1 -> JobA1).
        self.entity_names: dict[str, str] = {}
        self.observation_history: list[dict[str, Any]] = []

    def update(self, snapshot: dict[str, Any], observations: Iterable[dict[str, Any]]) -> None:
        """Update the RDF graph from the latest simulator state."""
        obs_list = list(observations)
        self.observation_history.extend(obs_list)

        # Rebuild from the ontology so stale state triples never accumulate.
        g = Graph()
        g.parse(self.ontology_path, format="turtle")
        g.bind("", EX)

        # 1. Machines and current machine states
        for machine_id, m_data in snapshot.get("machines", {}).items():
            self.remember(machine_id)
            m_uri = EX[machine_id]
            g.add((m_uri, RDF.type, EX.Machine))

            ws_id = m_data.get("workstation")
            if ws_id:
                self.remember(ws_id)
                g.add((m_uri, EX.locatedInWorkstation, EX[ws_id]))

            sensor_id = m_data.get("sensor")
            if sensor_id:
                self.remember(sensor_id)
                g.add((m_uri, EX.monitoredBy, EX[sensor_id]))

            state_str = m_data.get("state")
            if state_str in MACHINE_STATE_INDIVIDUALS:
                g.add((m_uri, EX.hasMachineState, MACHINE_STATE_INDIVIDUALS[state_str]))

        # 2. Products
        for product_id, p_data in snapshot.get("products", {}).items():
            self.remember(product_id)
            p_uri = EX[product_id]
            p_type = p_data.get("product_type")
            g.add((p_uri, RDF.type, EX.Product))
            if p_type in PRODUCT_TYPE_CLASSES:
                g.add((p_uri, RDF.type, PRODUCT_TYPE_CLASSES[p_type]))

        # 3. Production jobs, routes, completed operations, and active assignments
        for job_id, j_data in snapshot.get("jobs", {}).items():
            self.remember(job_id)
            job_uri = EX[job_id]
            g.add((job_uri, RDF.type, EX.ProductionJob))
            g.add((job_uri, EX.jobId, Literal(job_id, datatype=XSD.string)))

            product_id = j_data.get("product")
            if product_id:
                self.remember(product_id)
                g.add((job_uri, EX.producesProductType, EX[product_id]))

            job_state = j_data.get("state")
            if job_state in JOB_STATE_INDIVIDUALS:
                g.add((job_uri, EX.hasJobState, JOB_STATE_INDIVIDUALS[job_state]))

            assigned_machine = j_data.get("assigned_machine")
            if assigned_machine:
                self.remember(assigned_machine)
                g.add((job_uri, EX.assignedToMachine, EX[assigned_machine]))

            route = j_data.get("route", [])
            prev_step_uri = None
            for idx, op_name in enumerate(route):
                step_uri = EX[f"{job_id}_Step_{idx}"]
                g.add((step_uri, RDF.type, EX.OperationStep))
                g.add((step_uri, EX.stepIndex, Literal(idx, datatype=XSD.integer)))
                g.add((job_uri, EX.hasStep, step_uri))
                if op_name in OPERATION_INDIVIDUALS:
                    op_uri = OPERATION_INDIVIDUALS[op_name]
                    g.add((step_uri, EX.stepOperation, op_uri))
                    g.add((job_uri, EX.requiresOperation, op_uri))
                if prev_step_uri is not None:
                    g.add((prev_step_uri, EX.precedesStep, step_uri))
                prev_step_uri = step_uri

            completed_ops = j_data.get("completed_operations", [])
            for idx, op_name in enumerate(completed_ops):
                if op_name in OPERATION_INDIVIDUALS:
                    g.add((job_uri, EX.completedOperation, OPERATION_INDIVIDUALS[op_name]))
                if idx < len(route):
                    g.add((job_uri, EX.completedStep, EX[f"{job_id}_Step_{idx}"]))

        # 4. Observations from this step
        for obs in obs_list:
            self.observation_counter += 1
            obs_uri = EX[f"Obs_{self.observation_counter}"]
            g.add((obs_uri, RDF.type, EX.Observation))
            if "tick" in obs:
                g.add((obs_uri, EX.observationTick, Literal(int(obs["tick"]), datatype=XSD.integer)))
            if "observes" in obs and obs["observes"] in snapshot.get("machines", {}):
                g.add((obs_uri, EX.observesEntity, EX[obs["observes"]]))
            if "job" in obs and obs["job"] in snapshot.get("jobs", {}):
                g.add((obs_uri, EX.observesJob, EX[obs["job"]]))

        # for test, Save all explicit triples before reasoning
        explicit_triples = set(g)

        self.graph = g
        self.reason()
        #for test
        #self.get_inferred_triple(explicit_triples)
        #self.get_asp_results()

    
    #for test
    def get_inferred_triple(self,explicit_triples):
        # Get all newly inferred triples
        all_triples = set(self.graph)
        inferred_triples = set(self.graph) - explicit_triples

        ignored_predicates = {
            RDF.type,
            RDFS.domain,
            RDFS.range,
            RDFS.subClassOf,
            RDFS.subPropertyOf,
            OWL.equivalentProperty,
            OWL.sameAs,
        }

        ignored_names = {"Thing"}

        # Print all inferred triples
        print("\n========== ALL INFERRED TRIPLES ==========")

        
        #for s, p, o in sorted(inferred_triples, key=str):
        for s, p, o in sorted(all_triples, key=str):
            if p in ignored_predicates:
                continue

            if self.short_name(s) in ignored_names:
                continue

            if self.short_name(o) in ignored_names:
                continue
            # print(f"Subject:   {s}")
            # print(f"Predicate: {p}")
            # print(f"Object:    {o}")
            # print("------------------------------------------")
            print(f"{self.short_name(s)} -- {self.short_name(p)} --> {self.short_name(o)}")

        print(f"Total inferred triples: {len(inferred_triples)}")
        print("==========================================\n")


    # for test
    def get_asp_results(self) -> None:
        asp_str= self.to_asp()
        # Save to a .lp file
        output_path = Path(__file__).resolve().parents[1] / "asp"  / "generated_facts.lp"
        output_path.write_text(asp_str, encoding="utf-8")

        print(f"ASP facts saved to: {output_path}")


    #for tests
    def short_name(self,uri):
        return str(uri).split("#")[-1].split("/")[-1]


    def reason(self) -> None:
        """Materialize OWL 2 RL over the current asserted graph."""
        self.graph = run_owl_reasoner(self.graph)

    def query_file(self, path: Path) -> list[dict[str, str]]:
        """Provided SPARQL execution helper."""
        rows = self.graph.query(path.read_text(encoding="utf-8"))
        return [{str(key): str(value) for key, value in row.asdict().items()} for row in rows]

    def to_asp(self) -> str:
        """Use the KG-to-ASP adapter you complete."""
        return graph_to_asp(self.graph)

    def remember(self, identifier: str) -> None:
        """Register simulator IDs while you represent their entities in RDF."""
        self.entity_names[asp_name(identifier)] = identifier

    def simulator_name(self, identifier: str) -> str:
        """Resolve an ASP name for an action; register job IDs with remember()."""
        return self.entity_names.get(identifier, identifier.upper() if identifier.startswith("m") else identifier)