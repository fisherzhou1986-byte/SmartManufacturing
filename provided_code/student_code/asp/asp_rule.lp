% produce process:

% time
time(0..10).

% assume product type
%product(a;b;c).
product_type(product_a).
product_type(product_b).
product_type(product_c).

% assume the produce process of productA: 1. drilling -> Assembly -> Inspection
%product_process(drilling,assembly,inspection).
% product_process product type, step, process
% Product A
product_process(product_a, 1, drilling).
product_process(product_a, 2, assembly).
product_process(product_a, 3, inspection).

% Product B
product_process(product_b, 1, milling).
product_process(product_b, 2, assembly).
product_process(product_b, 3, inspection).

% Product C
product_process(product_c, 1, drilling).
product_process(product_c, 2, milling).
product_process(product_c, 3, inspection).

% assume the jobs may be in states such as Waiting, Processing, or Completed
% jobstate/1: Waiting,Processing,Completed
valid_job_state(waiting; processing; completed).
% job_state(waiting).
% job_state(processing).
% job_state(completed).

% job/1
% Production jobs
job(job1).
production_job(job1, product_a).

% Current job state
job_state(job1, processing).

% % job/4, product type productA, job's operation drilling and state processing and time 0
% job(a,drilling,processing,0).

%current_operation(job1, drilling).

% assume machine type
machine_type(m1, drillingMachine).
machine_type(m2, multiPurposeMachine).
machine_type(m3, millingMachine).
machine_type(m4, assemblyMachine).
machine_type(m5, assemblyMachine).
machine_type(m6, inspectionMachine).

% capable(m1, drilling).

% assume machine state.Machines may be in states such as Idle, Processing, or Unavailable
valid_machine_state(idle; processing; unavailable).
% Current machine states
machine_state(idle).
machine_state(processing).
machine_state(unavailable).


current_machine_state(m1,idle).

% assume operation drilling,milling,assembly,inspection
operation(drilling).
operation(milling).
operation(assembly).
operation(inspection).

% observation/3 observation state at time T, for example:
% new production jobs arrive;
% machines complete operations;
% machines become unavailable or recover; or
% products become ready for their next operations.
observation(waiting, job1,0).
observation(idle, m1, 0).
observation(unavailable, m2,0).
observation(completed,productA, 0).

% % Machine state observations
% machine_observation(m1, idle, 0).
% machine_observation(m2, unavailable, 0).

% % Job state observations
% job_observation(job1, waiting, 0).

% % Completed operation observations
% completed_operation(job1, drilling, 0).

