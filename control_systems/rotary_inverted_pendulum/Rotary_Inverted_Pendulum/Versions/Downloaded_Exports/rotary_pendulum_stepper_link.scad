// ============================================================
// ROTARY INVERTED PENDULUM - STEPPER LINK / SENSOR HUB
// Parametric OpenSCAD design
// Units: mm
//
// IMPORTANT ARCHITECTURE NOTE:
// The AS5600 must NOT rotate together with its magnet.
// This part therefore provides:
//   1) a rotating Ø6 mm magnet seat on the shaft/link axis
//   2) an OPTIONAL sensor mounting flange for a stationary
//      AS5600 bracket.
//
// If your AS5600 board is mounted directly to this rotating part,
// disable the sensor mount or use it only as a mechanical guide.
// ============================================================

$fn = 96;

// ============================================================
// A. MAIN USER PARAMETERS
// ============================================================

// ---------- Stepper shaft ----------
shaft_d              = 5.00;     // motor shaft diameter
shaft_flat_depth     = 0.50;     // D-flat depth measured radially
shaft_insert_depth   = 12.00;    // shaft engagement inside hub
shaft_clearance      = 0.15;     // radial FDM clearance

// ---------- Hub ----------
hub_outer_d           = 18.00;
hub_length            = 16.00;
hub_front_flange_d    = 22.00;
hub_front_flange_t    = 3.00;

// ---------- Pendulum interface ----------
pendulum_bore_d      = 8.20;     // CHANGE to match pendulum/bearing interface
pendulum_spigot_d    = 17.70;    // CHANGE to match lower pendulum boss
pendulum_spigot_len  = 5.50;
pendulum_retainer_t  = 3.00;

// ---------- Fasteners ----------
mount_screw_d         = 3.20;    // M3 clearance
mount_screw_head_d    = 6.00;
mount_screw_head_depth= 2.00;
mount_bolt_circle_d   = 14.00;
mount_screw_count     = 4;

// ---------- AS5600 magnet ----------
magnet_d              = 6.00;
magnet_pocket_d       = 6.20;    // FDM clearance
magnet_thickness      = 2.50;
magnet_pocket_depth   = 2.70;

// ---------- AS5600 sensor board ----------
sensor_mount_enabled  = true;

// PCB dimensions -- CHANGE THESE TO YOUR BOARD
sensor_pcb_x          = 17.00;
sensor_pcb_y          = 20.00;
sensor_pcb_t          = 1.60;

// Mount-hole parameters -- CHANGE TO YOUR BOARD
sensor_hole_d         = 3.20;
sensor_hole_x         = 13.00;
sensor_hole_y         = 16.00;

// Distance between sensor face and magnet face
sensor_air_gap        = 1.00;

// ---------- Wiring ----------
wire_channel_d        = 4.00;
wire_channel_width    = 5.00;
wire_exit_d           = 5.00;
wire_exit_angle       = 90;      // degrees around axis

// ---------- Printing ----------
bearing_clearance     = 0.15;
general_clearance     = 0.20;
edge_fillet           = 1.00;


// ============================================================
// B. DERIVED VALUES
// ============================================================

shaft_bore_d = shaft_d + 2*shaft_clearance;


// ============================================================
// C. UTILITY: D-SHAFT NEGATIVE
// ============================================================

module d_shaft_bore(depth)
{
    // Circular bore plus rectangular cut creating a D-flat.
    // The flat is on +X.
    rotate([0,90,0])
    {
        cylinder(d=shaft_bore_d, h=depth, center=true);

        translate([
            shaft_bore_d/2 - shaft_flat_depth,
            -shaft_bore_d/2,
            0
        ])
        cube([
            shaft_flat_depth + 1,
            shaft_bore_d,
            depth + 2
        ], center=true);
    }
}


// ============================================================
// D. MAGNET POCKET
// ============================================================

module magnet_pocket()
{
    // Pocket is coaxial with the motor shaft.
    //
    // Magnet sits in the rotating link.
    // AS5600 sensor must remain stationary.

    rotate([0,90,0])
    cylinder(
        d=magnet_pocket_d,
        h=magnet_pocket_depth + 0.1,
        center=false
    );
}


// ============================================================
// E. SHAFT HUB
// ============================================================

module shaft_hub()
{
    difference()
    {
        union()
        {
            // Main hub
            cylinder(
                d=hub_outer_d,
                h=hub_length,
                center=true
            );

            // Front flange
            translate([0,0,hub_length/2])
            cylinder(
                d=hub_front_flange_d,
                h=hub_front_flange_t,
                center=false
            );
        }

        // D-shaft bore
        d_shaft_bore(shaft_insert_depth + 2);

        // Front magnet pocket
        translate([
            0,
            0,
            hub_length/2 + hub_front_flange_t - magnet_pocket_depth
        ])
        cylinder(
            d=magnet_pocket_d,
            h=magnet_pocket_depth + 0.1,
            center=false
        );

        // Wiring channel through the hub
        translate([0,0,0])
        cylinder(
            d=wire_channel_d,
            h=hub_length + hub_front_flange_t + 2,
            center=true
        );

        // Radial wire exit
        rotate([0,0,wire_exit_angle])
        translate([
            hub_outer_d/2 - wire_channel_width/2,
            0,
            0
        ])
        cube([
            hub_outer_d,
            wire_channel_width,
            hub_length + 4
        ], center=true);
    }
}


// ============================================================
// F. PENDULUM SPIGOT
// ============================================================

module pendulum_spigot()
{
    difference()
    {
        cylinder(
            d=pendulum_spigot_d,
            h=pendulum_spigot_len,
            center=false
        );

        cylinder(
            d=pendulum_bore_d,
            h=pendulum_spigot_len + 1,
            center=false
        );
    }
}


// ============================================================
// G. PENDULUM RETAINER FLANGE
// ============================================================

module pendulum_retainer()
{
    difference()
    {
        cylinder(
            d=hub_front_flange_d,
            h=pendulum_retainer_t,
            center=false
        );

        cylinder(
            d=pendulum_bore_d + 2*general_clearance,
            h=pendulum_retainer_t + 1,
            center=false
        );

        // Four M3 mounting holes
        for (i=[0:mount_screw_count-1])
        {
            rotate([0,0,i*360/mount_screw_count])
            translate([
                mount_bolt_circle_d/2,
                0,
                0
            ])
            cylinder(
                d=mount_screw_d,
                h=pendulum_retainer_t + 1,
                center=false
            );
        }
    }
}


// ============================================================
// H. AS5600 STATIONARY SENSOR MOUNT
// ============================================================
//
// This flange is intended to attach to a NON-ROTATING bracket.
// It is deliberately separate from the rotating hub logic.
//
// Sensor center is aligned to the rotation axis.
//

module sensor_mount()
{
    if (sensor_mount_enabled)
    {
        mount_plate_x = sensor_pcb_x + 6;
        mount_plate_y = sensor_pcb_y + 6;

        difference()
        {
            // Flat mounting plate
            translate([
                -mount_plate_x/2,
                -mount_plate_y/2,
                hub_front_flange_t + hub_length/2 + sensor_air_gap
            ])
            cube([
                mount_plate_x,
                mount_plate_y,
                sensor_pcb_t
            ]);

            // Sensor center opening
            translate([
                0,
                0,
                hub_front_flange_t + hub_length/2 +
                sensor_air_gap - 0.5
            ])
            cylinder(
                d=magnet_pocket_d + 1,
                h=sensor_pcb_t + 2
            );

            // PCB mounting holes
            for (sx=[-1,1])
            for (sy=[-1,1])
            {
                translate([
                    sx*sensor_hole_x/2,
                    sy*sensor_hole_y/2,
                    hub_front_flange_t + hub_length/2 +
                    sensor_air_gap - 0.5
                ])
                cylinder(
                    d=sensor_hole_d,
                    h=sensor_pcb_t + 2
                );
            }
        }
    }
}


// ============================================================
// I. WIRING CHANNEL / COVER
// ============================================================

module wiring_channel()
{
    // Rear radial channel for AS5600 wires.
    //
    // This is intentionally oversized for:
    // VCC
    // GND
    // SDA
    // SCL

    rotate([0,0,wire_exit_angle])
    translate([
        -wire_channel_width/2,
        0,
        -hub_length/2
    ])
    cube([
        wire_channel_width,
        hub_outer_d + 4,
        hub_length + 2
    ]);
}


// ============================================================
// J. FINAL ROTATING LINK
// ============================================================

module rotating_link()
{
    difference()
    {
        union()
        {
            shaft_hub();

            // Pendulum-side spigot
            translate([
                0,
                0,
                hub_length/2 + hub_front_flange_t
            ])
            pendulum_spigot();

            // Retaining flange
            translate([
                0,
                0,
                hub_length/2 +
                hub_front_flange_t +
                pendulum_spigot_len
            ])
            pendulum_retainer();
        }

        // Central shaft axis remains open
        // Additional wiring route
        wiring_channel();
    }
}


// ============================================================
// K. ASSEMBLY
// ============================================================

// Rotating portion
rotating_link();

// Stationary AS5600 mounting guide
//
// IMPORTANT:
// This must be mechanically attached to the FRAME,
// not the rotating pendulum/link.
//
sensor_mount();


// ============================================================
// L. OPTIONAL DEBUG GEOMETRY
// ============================================================

// Uncomment for visualizing the magnet:
//
// %translate([0,0,hub_length/2 +
//               hub_front_flange_t - magnet_thickness])
// cylinder(d=magnet_d, h=magnet_thickness);

// Uncomment for visualizing the motor shaft:
//
// %translate([0,0,-hub_length/2])
// d_shaft_bore(shaft_insert_depth);
