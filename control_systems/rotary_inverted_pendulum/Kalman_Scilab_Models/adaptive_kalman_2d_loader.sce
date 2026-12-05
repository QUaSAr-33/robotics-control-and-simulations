// =============================================================
// Adaptive 2D Kalman Filter – Scilab/Xcos loader script
// =============================================================
// HOW TO USE:
//   1. Open Scilab
//   2. Run:  exec('adaptive_kalman_2d_loader.sce')
//      OR:   xcos('adaptive_kalman_2d.zcos')
//
// WHAT THIS FILTER DOES:
//   State:  [x; v]  (position, velocity)
//   Measurement:  z = x + noise
//   Gains K1, K2 are COMPUTED from covariance P, not constant!
//
// TWO FEEDBACK LOOPS:
//   State loop:   x,v → predict → correct → feedback
//   Confidence:   P   → predict → compute K → update → feedback
//
// PARAMETERS (tunable):
//   dt      – time step (s)
//   Q11,Q22 – process noise covariance  (bigger → trust model less)
//   R_meas  – measurement noise         (bigger → trust sensor less)
//   P**_init– initial covariance        (big = high initial uncertainty)
//
// EQUATIONS IMPLEMENTED IN XCOS:
//
// -- PREDICTION --
//   x_bar  = x_est + dt * v_est
//   v_bar  = v_est              (constant velocity model)
//   P11'   = P11 + dt*(P12+P21) + dt^2*P22 + Q11
//   P12'   = P12 + dt*P22 + Q12
//   P21'   = P21 + dt*P22 + Q21
//   P22'   = P22 + Q22
//
// -- KALMAN GAIN --
//   S      = P11' + R_meas
//   K1     = P11' / S
//   K2     = P21' / S
//
// -- CORRECTION --
//   error  = z - x_bar
//   x_new  = x_bar + K1 * error
//   v_new  = v_bar + K2 * error
//
// -- COVARIANCE UPDATE --
//   P11_new = (1 - K1) * P11'
//   P12_new = (1 - K1) * P12'
//   P21_new = P21' - K2 * P11'
//   P22_new = P22' - K2 * P12'
//
// SCOPES IN DIAGRAM:
//   x_est  – estimated position (should track sine wave)
//   v_est  – estimated velocity
//   K1_gain– Kalman gain (starts high, decays as P shrinks)
//   P11_cov– position variance (shows filter confidence growing)
//
// =============================================================

// --- Parameters (also set in diagram Context) ---
dt       = 0.1;
Q11      = 0.01;   // process noise: position
Q12      = 0;
Q21      = 0;
Q22      = 0.01;   // process noise: velocity
R_meas   = 1.0;    // measurement noise variance
P11_init = 10;     // initial uncertainty: position
P12_init = 0;
P21_init = 0;
P22_init = 10;     // initial uncertainty: velocity

// --- Load Xcos libraries ---
loadXcosLibs();

// --- Open the diagram ---
xcos(get_absolute_file_path('adaptive_kalman_2d_loader.sce') + 'adaptive_kalman_2d.zcos');

// =============================================================
// ALTERNATIVELY: build from scratch using Scilab API
// Uncomment below to generate the diagram programmatically
// (this always works regardless of .zcos format version)
// =============================================================

/*
loadXcosLibs();

scs_m = scicos_diagram();
scs_m.props.title   = 'Adaptive 2D Kalman Filter';
scs_m.props.tf      = 30;      // simulation end time
scs_m.props.context = ['dt=0.1;', ...
                        'Q11=0.01; Q12=0; Q21=0; Q22=0.01;', ...
                        'R_meas=1.0;', ...
                        'P11_init=10; P12_init=0; P21_init=0; P22_init=10;'];

// ---- Clock ----
clk         = CLOCK_c('define');
clk.graphics.orig = [20, 360];
clk.graphics.sz   = [60, 40];
clk.model.rpar    = 1;   // period

// ---- Sine signal (true position) ----
sig         = GENSIN_f('define');
sig.graphics.orig = [20, 220];
sig.graphics.sz   = [80, 40];

// ---- Random noise ----
nz          = RANDBLK_f('define');
nz.graphics.orig = [20, 140];
nz.graphics.sz   = [80, 40];

// ---- SUM: z = sine + noise ----
sum_z       = BIGSOM_f('define');
sum_z.graphics.orig = [130, 185];
sum_z.graphics.sz   = [50, 50];
sum_z.model.rpar    = [1;1];

// ---- State registers ----
x_reg       = DOLLAR_m('define');
x_reg.graphics.orig = [560, 140];
x_reg.graphics.sz   = [70, 50];
x_reg.model.ipar    = 1;
x_reg.model.rpar    = 0;   // initial x_est = 0

v_reg       = DOLLAR_m('define');
v_reg.graphics.orig = [560, 240];
v_reg.graphics.sz   = [70, 50];
v_reg.model.ipar    = 1;
v_reg.model.rpar    = 0;   // initial v_est = 0

// ---- GAIN: dt * v_est ----
dt_gain     = GAINBLK_f('define');
dt_gain.graphics.orig = [680, 245];
dt_gain.graphics.sz   = [70, 40];
dt_gain.model.rpar    = evstr('dt');

// ---- SUM: x_bar = x_est + dt*v_est ----
sum_xbar    = BIGSOM_f('define');
sum_xbar.graphics.orig = [800, 145];
sum_xbar.graphics.sz   = [50, 50];
sum_xbar.model.rpar    = [1;1];

// ---- SUM: error = z - x_bar ----
sum_err     = BIGSOM_f('define');
sum_err.graphics.orig = [900, 145];
sum_err.graphics.sz   = [50, 50];
sum_err.model.rpar    = [1;-1];

// ADD all objects to diagram
scs_m.objs(1)  = clk;
scs_m.objs(2)  = sig;
scs_m.objs(3)  = nz;
scs_m.objs(4)  = sum_z;
scs_m.objs(5)  = x_reg;
scs_m.objs(6)  = v_reg;
scs_m.objs(7)  = dt_gain;
scs_m.objs(8)  = sum_xbar;
scs_m.objs(9)  = sum_err;

// NOTE: Full wiring requires many more blocks (P registers,
// gain computation, covariance update, scopes).
// Use the .zcos file for the complete diagram.
// This code section shows the API pattern.

xcos(scs_m);
*/
