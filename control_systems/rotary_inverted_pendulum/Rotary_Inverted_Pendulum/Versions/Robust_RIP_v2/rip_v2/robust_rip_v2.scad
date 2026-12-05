// ============================================================
// ROBUST ROTARY INVERTED PENDULUM V2
// Clean parametric OpenSCAD design
//
// Requested changes:
//   +30 mm pendulum length
//   nominal 9 mm pivot/shaft
//   two coaxial bearings
//   AS5600 moved to rear/end face
//   dedicated Ø6 mm magnet carrier
//   protected/open printable wiring channel
//
// part = "assembly", "arm", "pendulum", "magnet", "spacer"
// ============================================================

$fn = 96;
part = "assembly";

// ---------------- BEARINGS ----------------
bearing_id       = 9.00;      // nominal pivot shaft
bearing_od       = 24.00;
bearing_width    = 7.00;
bearing_clearance= 0.20;      // radial clearance each side
bearing_pocket_d = bearing_od + 2*bearing_clearance;
bearing_pocket_w = 7.20;

bearing1_x       = 44.80;
bearing2_x       = 52.80;
bearing_gap      = 1.00;

pivot_shaft_d    = 9.00;
pivot_bore_d     = pivot_shaft_d + 0.25;

// ---------------- ARM ----------------
arm_x0          = -14.00;
arm_x1          = 60.00;
arm_body_len    = arm_x1-arm_x0;
arm_width       = 28.00;
arm_height      = 28.00;
arm_corner_r    = 4.00;

bearing_housing_d = 30.00;
bearing_housing_x0= 43.80;
bearing_housing_l = 16.20;

// Motor shaft
motor_shaft_d   = 5.00;
motor_clearance = 0.20;
motor_bore_d    = motor_shaft_d + 2*motor_clearance;
motor_flat      = 0.60;
motor_insert    = 12.00;
clamp_hole_d    = 3.20;
clamp_x         = -6.00;

// ---------------- AS5600 ----------------
magnet_d        = 6.00;
magnet_pocket_d = 6.20;
magnet_t        = 2.50;
magnet_depth    = 2.70;
magnet_carrier_d= 12.50;
magnet_carrier_l= 4.00;

sensor_plate_t  = 2.50;
sensor_plate_y  = 24.00;
sensor_plate_z  = 24.00;
sensor_hole_d   = 3.20;
sensor_hole_y   = 13.00;
sensor_hole_z   = 16.00;
sensor_window_d = 8.00;
sensor_gap      = 1.20;

// ---------------- WIRING ----------------
wire_w          = 5.00;
wire_h          = 4.00;
wire_depth      = 2.80;
wire_x0         = 5.00;
wire_x1         = 58.00;
wire_z          = -2.00;

// ---------------- PENDULUM ----------------
pendulum_extension = 30.00;
ring_center        = 64.00 + pendulum_extension; // 94 mm
ring_outer_d       = 32.00;
ring_inner_d       = 26.00;
bottom_outer_d     = 18.00;
neck_w             = 10.00;
plate_t            = 6.00;
pendulum_bore_d    = 9.25;

// ============================================================
// UTILITY: CYLINDER ALONG X
// ============================================================
module cyl_x(d,h,x,y=0,z=0)
{
    translate([x,y,z]) rotate([0,90,0])
        cylinder(d=d,h=h,center=false);
}

// ============================================================
// MOTOR D-BORE
// ============================================================
module motor_d_bore()
{
    cyl_x(motor_bore_d,motor_insert+0.20,arm_x0-0.10,0,0);

    // D-flat on +Y side
    translate([
        arm_x0-0.15,
        motor_bore_d/2-motor_flat,
        -motor_bore_d/2
    ])
    cube([motor_insert+0.40,motor_flat+1,motor_bore_d]);
}

// ============================================================
// ARM BODY
// ============================================================
module arm_body()
{
    // 74 x 28 x 28 rounded enclosure, visually close to supplied arm.
    translate([(arm_x0+arm_x1)/2,0,0])
    minkowski()
    {
        cube([
            arm_body_len-2*arm_corner_r,
            arm_width-2*arm_corner_r,
            arm_height-2*arm_corner_r
        ],center=true);
        sphere(r=arm_corner_r,$fn=32);
    }
}

// ============================================================
// BEARING POCKETS
// ============================================================
module bearing_pockets()
{
    cyl_x(bearing_pocket_d,bearing_pocket_w,bearing1_x);
    cyl_x(bearing_pocket_d,bearing_pocket_w,bearing2_x);

    // Shaft passage between and through the bearing seats.
    cyl_x(
        pivot_bore_d,
        bearing2_x+bearing_pocket_w-bearing1_x+1,
        bearing1_x-0.5
    );
}

// ============================================================
// LOCAL REINFORCEMENT AROUND BEARINGS
// ============================================================
module bearing_housing()
{
    cyl_x(bearing_housing_d,bearing_housing_l,
          bearing_housing_x0,0,0);
}

// ============================================================
// REAR RETAINER RING
// ============================================================
module rear_retainer()
{
    difference()
    {
        cyl_x(28.0,1.30,59.70,0,0);
        cyl_x(bearing_pocket_d,1.50,59.60,0,0);
    }
}

// ============================================================
// REAR AS5600 MOUNT
// ============================================================
module sensor_mount()
{
    // Four standoffs keep the PCB physically separated from the rotating shaft.
    for(sy=[-1,1]) for(sz=[-1,1])
    {
        cyl_x(5.0,sensor_gap,60.00,
              sy*9.50,
              sz*9.50);
    }

    // PCB support plate.
    difference()
    {
        translate([60.00+sensor_gap,-sensor_plate_y/2,-sensor_plate_z/2])
            cube([sensor_plate_t,sensor_plate_y,sensor_plate_z]);

        // Center reference opening.
        cyl_x(sensor_window_d,sensor_plate_t+0.50,60.00+sensor_gap-0.10,0,0);

        // Four PCB mounting holes.
        for(sy=[-1,1]) for(sz=[-1,1])
        {
            cyl_x(sensor_hole_d,sensor_plate_t+0.50,60.00+sensor_gap-0.10,
                  sy*sensor_hole_y/2,
                  sz*sensor_hole_z/2);
        }
    }
}

// ============================================================
// WIRING CHANNEL
// ============================================================
module wiring_channel()
{
    // Open side channel: printable without internal support.
    translate([wire_x0,-14.01,wire_z])
        cube([wire_x1-wire_x0,wire_depth,wire_h]);

    // Turn into the rear encoder area.
    translate([wire_x1-5,-14.01,-2.0])
        cube([5.1,wire_depth,8.0]);
}

// ============================================================
// ARM
// ============================================================
module arm()
{
    difference()
    {
        union()
        {
            arm_body();
            bearing_housing();
            rear_retainer();
            sensor_mount();
        }

        bearing_pockets();
        motor_d_bore();

        // M3 radial clamp/set-screw hole.
        translate([clamp_x,0,0])
            rotate([90,0,0])
                cylinder(d=clamp_hole_d,h=34,center=true);

        wiring_channel();
    }
}

// ============================================================
// PENDULUM PROFILE
// ============================================================
module pendulum_profile()
{
    // Main circular sections.
    translate([0,ring_center]) circle(d=ring_outer_d);
    circle(d=bottom_outer_d);

    // Straight 10 mm neck. Its original straight section was about
    // 38.93 mm; adding 30 mm gives about 68.93 mm.
    translate([-neck_w/2,8.50])
        square([neck_w,ring_center-16.0-8.50]);

    // Lower transition.
    hull()
    {
        translate([0,8.50]) circle(d=neck_w);
        translate([0,6.00]) circle(d=bottom_outer_d);
    }

    // Upper transition.
    hull()
    {
        translate([0,77.40]) circle(d=neck_w);
        translate([0,82.00]) circle(d=20.0);
        translate([0,84.00]) circle(d=ring_outer_d);
    }
}

// ============================================================
// PENDULUM
// ============================================================
module pendulum()
{
    difference()
    {
        // Build profile in XY and rotate so the 6 mm thickness is along Y.
        rotate([90,0,0])
            linear_extrude(height=plate_t,center=true)
                difference()
                {
                    pendulum_profile();
                    translate([0,ring_center])
                        circle(d=ring_inner_d);
                }

        // Nominal 9 mm pivot, with 0.25 mm print clearance.
        rotate([90,0,0])
            translate([0,0,0])
                cylinder(d=pendulum_bore_d,h=30,center=true);
    }

    // Strengthened lower pivot boss: Ø18 x 17 mm.
    difference()
    {
        // Original boss depth: Y = -3 .. +14 mm.
        translate([0,5.5,0])
            rotate([90,0,0])
                cylinder(d=bottom_outer_d,h=17,center=true);

        translate([0,5.5,0])
            rotate([90,0,0])
                cylinder(d=pendulum_bore_d,h=19,center=true);
    }
}

// ============================================================
// MAGNET CARRIER
// ============================================================
module magnet_carrier()
{
    difference()
    {
        cyl_x(magnet_carrier_d,magnet_carrier_l,0,0,0);
        cyl_x(pivot_shaft_d+0.20,magnet_carrier_l+0.30,-0.10,0,0);

        // Sensor-facing Ø6.2 mm pocket, 2.7 mm deep.
        cyl_x(magnet_pocket_d,magnet_depth+0.10,
              magnet_carrier_l-magnet_depth,0,0);

        // M3 radial locking screw.
        rotate([0,90,0])
            translate([0,0,magnet_carrier_l/2])
                cylinder(d=3.2,h=magnet_carrier_d+2,center=true);
    }
}

// ============================================================
// BEARING INNER SPACER
// ============================================================
module bearing_spacer()
{
    difference()
    {
        cyl_x(12.0,bearing_gap,bearing1_x+bearing_width,0,0);
        cyl_x(pivot_bore_d+0.20,bearing_gap+0.20,
              bearing1_x+bearing_width-0.10,0,0);
    }
}

// ============================================================
// ASSEMBLY PREVIEW
// ============================================================
module assembly()
{
    // Arm is fixed in this preview.
    color("gray") arm();

    // Pendulum original Y-axis -> arm X-axis.
    // The original positive-Y boss face sits at x=60.
    translate([46,0,0])
        rotate([0,0,-90])
            color("silver") pendulum();

    // Magnet carrier, sensor-facing pocket at x=60.
    translate([56,0,0])
        color("gold") magnet_carrier();

    // Bearing display solids.
    %cyl_x(bearing_od,bearing_width,bearing1_x);
    %cyl_x(bearing_od,bearing_width,bearing2_x);
    %bearing_spacer();

    // Shaft display.
    %cyl_x(pivot_shaft_d,28,39,0,0);
}

if(part=="arm") arm();
else if(part=="pendulum") pendulum();
else if(part=="magnet") magnet_carrier();
else if(part=="spacer") bearing_spacer();
else assembly();
