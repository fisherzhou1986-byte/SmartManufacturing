% TODO Task 6: implement production-job assignment.
%  determine which production jobs are ready for processing;
%  identify available machines capable of performing the required operations;
%  generate possible assignments of ready jobs to suitable machines;
%  select valid assignments while respecting operational constraints.

%  a job cannot be assigned to more than one machine at a time;
%  a machine cannot process more than one job at a time;
%  a job can only be assigned to a machine capable of performing its required operation;
%  unavailable machines cannot be assigned new jobs.
% Derive available machines.
available(M) :- machine(M), machine_state(M, idle).

% Derive ready production jobs.
ready_job(J) :- job(J), job_state(J,waiting).

% Derive suitable job-machine pairs using capable/2.
next_step(J,S) :- job_step(J,S),not precedes_step(_,S), not completed_step(J,S).
next_step(J,S) :- job_step(J,S), completed_step(J,S1), precedes_step(S1,S), not completed_step(J,S).

suitable(J, M) :- ready_job(J), next_step(J,S), step_operation(S,O), capable(M,O),available(M).



% Add a choice rule for alternative assignments.

% Add integrity constraints:
% - one machine per job;
% - one job per machine;
% - only suitable and available machines may be selected.
{assign(J,M): suitable(J, M)} <=1 :- ready_job(J).
:- machine(M), #count { J : assign(J,M) } > 1.
%:- machine_state(M, unavailable), assign(J,M).

% Optional: optimize the number or quality of assignments.

% #show available/1.
% #show ready_job/1.
% #show suitable/2.
#show assign/2.
