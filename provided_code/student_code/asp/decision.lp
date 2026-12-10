% Next uncompleted step index for a job:
% A step at index Idx is uncompleted if completed_step(J, Idx) does not hold,
% and no earlier uncompleted step exists for J.
uncompleted_step(J, Idx) :-
    step_op(J, Idx, _),
    not completed_step(J, Idx).

earlier_uncompleted(J, Idx2) :-
    uncompleted_step(J, Idx1),
    uncompleted_step(J, Idx2),
    Idx1 < Idx2.

next_step(J, Idx, Op) :-
    step_op(J, Idx, Op),
    uncompleted_step(J, Idx),
    not earlier_uncompleted(J, Idx).

% Derive ready production jobs.
ready_step(J, Idx, Op) :-
    job(J),
    job_state(J, waiting),
    not assigned_to(J, _),
    next_step(J, Idx, Op).

ready_job(J) :-
    ready_step(J, _, _).

% Derive available machines.
available(M) :-
    machine(M),
    machine_state(M, idle),
    not assigned_to(_, M).

% Derive suitable job-machine pairs using capable/2.
suitable(J, M) :-
    ready_step(J, _, Op),
    machine(M),
    capable(M, Op).

% Choice rule for alternative assignments.
{ assign(J, M) : suitable(J, M), available(M) } :-
    ready_job(J).

% Integrity constraints:
% 1. At most one machine per job.
:- ready_job(J), #count { M : assign(J, M) } > 1.

% 2. At most one job per machine.
:- machine(M), #count { J : assign(J, M) } > 1.

% 3. Only suitable and available machines may be selected.
:- assign(J, M), not suitable(J, M).
:- assign(J, M), not available(M).

% Optional: maximize the number of valid assignments made in this tick.
#maximize { 1, J, M : assign(J, M) }.

#show available/1.
#show ready_job/1.
#show suitable/2.
#show assign/2.