% Headless Octave run of the MATLAB implementation (replication helper).
% Runs matlab/examples/main_localization.m and reports the RMSE.
set(0, 'defaultfigurevisible', 'off');
root = getenv('UKFM_MATLAB'); if isempty(root), root = '/opt/ukfm/matlab'; end
addpath(root); addpath(genpath(fullfile(root, 'examples')));
addpath(genpath(fullfile(root, 'benchmarks')));
addpath(genpath(fullfile(root, 'ukfm'))); addpath(genpath(fullfile(root, 'geometry')));
addpath(fullfile(fileparts(mfilename('fullpath')), 'octave_stubs'));  % shadows upstream plot
rand('seed', 0); randn('seed', 0);
main_localization;   % script: leaves states, ukf_states in the workspace
N = numel(states); ea = zeros(N, 1); ep = zeros(N, 1);
for n = 1:N
  R = states(n).Rot' * ukf_states(n).Rot; ea(n) = atan2(R(2,1), R(1,1));
  ep(n) = norm(states(n).p - ukf_states(n).p);
end
fprintf('[octave] main_localization: %d steps, rot RMSE %.3f deg, pos RMSE %.3f m\n', ...
  N, sqrt(mean((ea*180/pi).^2)), sqrt(mean(ep.^2)));
if all(isfinite([ea; ep])) && sqrt(mean(ep.^2)) < 5
  fprintf('[octave] RESULT: PASS\n');
else
  fprintf('[octave] RESULT: FAIL\n'); exit(1);
end
