ROBUST ROTARY INVERTED PENDULUM V2
===================================

Design changes requested:
- Pendulum length increased by exactly 30 mm: 89 -> 119 mm overall.
- Pendulum nominal pivot/shaft changed to 9 mm (printed bore 9.25 mm).
- Two coaxial 9 x 24 x 7 mm bearing envelopes are used by default.
- Bearings are separated axially by a 1 mm spacer gap.
- AS5600 moved to the rear/end face of the arm.
- Dedicated rotating magnet carrier: nominal 6 x 2.5 mm magnet,
  pocket 6.2 mm diameter x 2.7 mm depth.
- Nominal magnet-to-sensor gap in the CAD assembly: 1.20 mm.
- Open wiring channel on the arm side for four AS5600 wires.
- Rear bearing retaining ring and local bearing housing reinforcement.

DEFAULT BEARING:
609-style envelope: 9 mm ID, 24 mm OD, 7 mm width.
Change bearing_id, bearing_od and bearing_width in the SCAD if a different bearing is used.

IMPORTANT:
The uploaded STL was a triangulated mesh. The clean STEP files are a parametric
CAD reconstruction guided by the measured envelope and features, not a one-to-one
B-rep conversion of every STL triangle.

FILES:
- robust_rip_v2.scad              Main editable OpenSCAD design
- arm_v2_clean.step               Clean CAD arm/link
- pendulum_v2_clean.step          Clean CAD pendulum
- magnet_carrier_v2.step          AS5600 magnet carrier
- bearing_inner_spacer_v2.step    Inner-race spacer
- assembly_preview_v2.step        Placement/checking assembly
- *_print.stl                     Print-ready STL exports
- make_rip_v2.py                  CadQuery generator for the STEP versions

AXIS CONVENTION:
Arm/bearing shaft axis = X
Pendulum original CAD thickness axis = Y
In assembly preview the pendulum is rotated so its pivot axis becomes X.

AS5600 ALIGNMENT:
Sensor PCB is mounted on the arm's rear face. The magnet carrier is keyed to the
9 mm pivot shaft and faces the PCB. The two bearings support the shaft over a
longer span, reducing angular wobble and therefore reducing magnet eccentricity/tilt.
The 355 -> 5 degree behavior can also be a normal 360-degree wraparound when the
true angle crosses zero; the mechanical redesign is intended to prevent unwanted
motion of that zero crossing caused by shaft wobble.
