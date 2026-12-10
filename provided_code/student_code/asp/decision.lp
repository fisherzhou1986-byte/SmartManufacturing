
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
% maximize more assign
#maximize { 1,J,M : assign(J,M) }.

% #show available/1.
% #show ready_job/1.
% #show suitable/2.
#show assign/2.
