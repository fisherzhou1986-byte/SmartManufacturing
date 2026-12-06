from pathlib import Path
from rdflib import Namespace

from student_code.src.digital_twin import DigitalTwin
from simulator.simulator import ManufacturingSimulator

ROOT = Path(__file__).resolve().parents[2]

EX = Namespace("https://example.org/krr-manufacturing#")

# Create simulator and digital twin
simulator = ManufacturingSimulator.from_file(
    ROOT / "simulator" / "scenarios" / "normal_flow.json"
)

twin = DigitalTwin(
    ROOT / "student_code" / "ontology" / "manufacturing.ttl"
)

# Get initial data
observations = simulator.observations()
snapshot = simulator.snapshot()

# Update RDF graph and perform reasoning
twin.update(snapshot, observations)

# Print inferred capabilities
print("\n========== MACHINE CAPABILITIES ==========")

for machine, operation in sorted(
    twin.graph.subject_objects(EX.canPerformOperation),
    key=lambda x: (str(x[0]), str(x[1]))
):
    print(machine, "can perform", operation)

print("==========================================")