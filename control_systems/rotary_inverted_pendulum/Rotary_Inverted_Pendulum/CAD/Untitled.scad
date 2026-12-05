// ============================================================
// Rotary Inverted Pendulum
// Exact original STL + AS5600 magnet pocket
// Units: mm
// ============================================================

$fn = 96;

// ------------------------------------------------------------
// AS5600 MAGNET PARAMETERS
// ------------------------------------------------------------

// Nominal magnet: Ø6 x 2.5 mm
// Slight clearance for 3D printing
magnet_d = 6.2;

// Pocket depth
magnet_depth = 2.7;


// ------------------------------------------------------------
// ORIGINAL PENDULUM
// ------------------------------------------------------------

module original_pendulum()
{
    import("pendulum.stl", convexity=10);
}


// ------------------------------------------------------------
// AS5600 MAGNET POCKET
// ------------------------------------------------------------

module magnet_pocket()
{
    // Original STL coordinate system:
    //
    // X = horizontal
    // Y = depth
    // Z = pendulum length
    //
    // Lower pivot axis:
    // X = 0
    // Z = 0
    //
    // Outer end of boss:
    // Y = 14 mm

    translate([
        0,
        14 - magnet_depth,
        0
    ])
    rotate([-90,0,0])
    cylinder(
        h = magnet_depth + 0.10,
        d = magnet_d
    );
}


// ------------------------------------------------------------
// FINAL PART
// ------------------------------------------------------------

difference()
{
    original_pendulum();

    magnet_pocket();
}