import cadquery as cq
from cadquery import exporters
from math import pi, cos, sin

# ============================================================
# PARAMETRIC ROBUST ROTARY INVERTED PENDULUM V2
# Clean CAD reconstruction guided by supplied arm.stl/pendulum.stl
# ============================================================

# ---------------- Bearing / pivot ----------------
bearing_id = 9.0
bearing_od = 24.0
bearing_width = 7.0
bearing_pocket_width = 7.20
bearing_clearance = 0.20
bearing_pocket_d = bearing_od + 2*bearing_clearance
bearing1_x = 44.8
bearing2_x = 52.8
bearing_gap = 1.0

shaft_d = 9.0
shaft_clearance = 0.20
pendulum_bore_d = shaft_d + 2*shaft_clearance

# ---------------- Arm envelope ----------------
arm_xmin = -14.0
arm_xmax = 60.0
arm_half_y = 14.0
arm_half_z = 14.0
right_fillet = 4.0
bearing_housing_od = 30.0
bearing_housing_x0 = 43.8
bearing_housing_len = 16.2

# ---------------- Stepper shaft ----------------
stepper_shaft_d = 5.0
stepper_bore_clearance = 0.20
stepper_bore_d = stepper_shaft_d + 2*stepper_bore_clearance
stepper_flat_depth = 0.60
stepper_insert_depth = 12.0
clamp_hole_d = 3.2
clamp_x = -6.0

# ---------------- AS5600 ----------------
magnet_d = 6.0
magnet_pocket_d = 6.2
magnet_thickness = 2.5
magnet_pocket_depth = 2.7
magnet_carrier_od = 12.5
magnet_carrier_len = 4.0

sensor_plate_t = 2.5
sensor_plate_y = 24.0
sensor_plate_z = 24.0
sensor_pcb_y = 17.0
sensor_pcb_z = 20.0
sensor_hole_d = 3.2
sensor_hole_spacing_y = 13.0
sensor_hole_spacing_z = 16.0
sensor_window_d = 8.0
sensor_gap = 1.20

# ---------------- Wiring ----------------
wire_channel_x0 = 5.0
wire_channel_x1 = 58.0
wire_channel_y0 = -14.05
wire_channel_depth = 2.8
wire_channel_z0 = -2.0
wire_channel_height = 4.0

# ---------------- Pendulum ----------------
length_extension = 30.0
original_ring_center_z = 64.0
ring_center_z = original_ring_center_z + length_extension
outer_top_d = 32.0
inner_top_d = 26.0
bottom_outer_d = 18.0
neck_w = 10.0
main_t = 6.0
boss_y0 = -3.0
boss_y1 = 14.0
boss_len = boss_y1 - boss_y0


def arm_body():
    # Rounded rectangular/capsule-like body matching the measured 74 x 28 x 28 envelope.
    # Build X-Z profile on XZ plane, then extrude 28 mm in Y.
    wp = cq.Workplane("XZ")
    profile = (
        wp.moveTo(0, -14)
          .lineTo(56, -14)
          .radiusArc((60, -10), 4)
          .lineTo(60, 10)
          .radiusArc((56, 14), 4)
          .lineTo(0, 14)
          .threePointArc((-14, 0), (0, -14))
          .close()
          .extrude(14, both=True)
    )
    return profile


def cyl_x(d, length, x0, y=0, z=0):
    return (cq.Workplane("YZ", origin=(x0, y, z))
            .circle(d/2).extrude(length))


def arm_clean():
    body = arm_body()

    # Local bearing bulge for additional radial material around the two 9x24x7 bearings.
    housing = cyl_x(bearing_housing_od, bearing_housing_len,
                     bearing_housing_x0, 0, 0)
    arm = body.union(housing)

    # Bearing seats: two axially-separated 609-style pockets.
    seat1 = cyl_x(bearing_pocket_d, bearing_pocket_width,
                  bearing1_x, 0, 0)
    seat2 = cyl_x(bearing_pocket_d, bearing_pocket_width,
                  bearing2_x, 0, 0)
    arm = arm.cut(seat1).cut(seat2)

    # Continuous 9 mm shaft passage through both bearing inner races.
    pass_len = (bearing2_x + bearing_width) - (bearing1_x) + 1.0
    passage = cyl_x(pendulum_bore_d, pass_len, bearing1_x-0.5, 0, 0)
    arm = arm.cut(passage)

    # Stepper D-bore at motor end.
    shaft = cyl_x(stepper_bore_d, stepper_insert_depth + 0.2,
                  arm_xmin-0.05, 0, 0)
    # D-flat on +Y side.
    dflat = (cq.Workplane("XY")
             .box(stepper_insert_depth+0.4, stepper_flat_depth+1.0,
                  stepper_bore_d, centered=(False, False, True))
             .translate((arm_xmin-0.1,
                         stepper_bore_d/2-stepper_flat_depth,
                         0)))
    arm = arm.cut(shaft).cut(dflat)

    # M3 radial clamp screw at motor end.
    clamp = (cq.Workplane("YZ", origin=(clamp_x,0,0))
             .center(0,0).circle(clamp_hole_d/2).extrude(34, both=True))
    arm = arm.cut(clamp)

    # Rear bearing retaining ring, preventing second bearing walk-out.
    ret_outer = cyl_x(bearing_housing_od-1.0, 1.2, 59.6, 0, 0)
    ret_inner = cyl_x(bearing_pocket_d, 1.4, 59.5, 0, 0)
    ret = ret_outer.cut(ret_inner)
    arm = arm.union(ret)

    # Back AS5600 mount: four rigid stand-offs support the PCB from the
    # rear of the arm while leaving the magnet axis completely unobstructed.
    post_x0 = 60.0
    post_len = sensor_gap
    post_r = 2.5
    post_offset_y = 9.5
    post_offset_z = 9.5
    posts = None
    for sy in (-1,1):
        for sz in (-1,1):
            post = cyl_x(post_r*2, post_len, post_x0,
                         sy*post_offset_y, sz*post_offset_z)
            posts = post if posts is None else posts.union(post)

    plate = (cq.Workplane("YZ", origin=(60.0+sensor_gap,0,0))
             .rect(sensor_plate_y, sensor_plate_z)
             .extrude(sensor_plate_t))
    window = cyl_x(sensor_window_d, sensor_plate_t+0.5, 60.0+sensor_gap-0.1, 0, 0)
    plate = plate.cut(window)
    for sy in (-1,1):
        for sz in (-1,1):
            hole = cyl_x(sensor_hole_d, sensor_plate_t+0.5, 60.0+sensor_gap-0.1,
                         sy*sensor_hole_spacing_y/2,
                         sz*sensor_hole_spacing_z/2)
            plate = plate.cut(hole)
    arm = arm.union(posts).union(plate)

    # Wiring groove on the negative-Y side. Open channel = printable without support.
    channel = (cq.Workplane("XY")
               .box(wire_channel_x1-wire_channel_x0,
                    wire_channel_depth,
                    wire_channel_height,
                    centered=(False,False,False))
               .translate((wire_channel_x0,
                           wire_channel_y0-wire_channel_depth,
                           wire_channel_z0)))
    arm = arm.cut(channel)

    return arm


def pendulum_profile_2d():
    """Clean parametric reconstruction of the supplied silhouette.
    Dimensions are taken from the supplied STL: OD32 top ring, OD18 lower
    pivot, 10 mm neck, top center at 64 mm. The neck is extended +30 mm.
    """
    from shapely.geometry import Point, box
    from shapely.ops import unary_union

    neck_bottom = 8.48528099
    neck_top_original = 47.41687775
    neck_top = neck_top_original + length_extension

    top = Point(0, ring_center_z).buffer(outer_top_d/2, resolution=128)
    bottom = Point(0, 0).buffer(bottom_outer_d/2, resolution=128)
    neck = box(-neck_w/2, neck_bottom, neck_w/2, neck_top)

    lower_transition = unary_union([
        Point(0, neck_bottom).buffer(neck_w/2, resolution=64),
        Point(0, 4.0).buffer(bottom_outer_d/2, resolution=64),
    ]).convex_hull

    upper_transition = unary_union([
        Point(0, neck_top).buffer(neck_w/2, resolution=64),
        Point(0, 79.5).buffer(11.0, resolution=64),
        Point(0, 84.0).buffer(outer_top_d/2, resolution=64),
    ]).convex_hull

    shape = unary_union([bottom, neck, lower_transition,
                         upper_transition, top]).buffer(0)
    return list(shape.exterior.coords)


def pendulum_clean():
    outer_pts = pendulum_profile_2d()
    outer = cq.Workplane("XZ").polyline(outer_pts).close().extrude(main_t/2, both=True)

    # Through Ø26 opening in the ring. A thin center disk reproduces the inset
    # feature visible in the supplied STL; it is recessed into the 6 mm plate.
    opening = cq.Workplane("XZ").center(0,ring_center_z).circle(inner_top_d/2).extrude(8, both=True)
    pend = outer.cut(opening)

    inset_disk = (cq.Workplane("XZ", origin=(0,1.05,0))
                  .center(0,ring_center_z).circle(inner_top_d/2)
                  .extrude(2.1))
    pend = pend.union(inset_disk)

    # Strengthened lower pivot boss: Ø18 mm all the way through the 17 mm
    # original boss depth, now bored for a nominal Ø9 mm shaft.
    boss = (cq.Workplane("XZ", origin=(0,boss_y1,0))
            .center(0,0).circle(bottom_outer_d/2)
            .extrude(boss_len))
    pend = pend.union(boss)

    pivot = (cq.Workplane("XZ", origin=(0,boss_y1+0.5,0))
             .center(0,0).circle(pendulum_bore_d/2)
             .extrude(boss_len+1.0))
    pend = pend.cut(pivot)
    return pend

def bearing_inner_spacer():
    # 1 mm inner-race spacer between the two bearings.
    return (cq.Workplane("YZ")
            .circle(6.0)
            .circle((shaft_d+0.25)/2)
            .extrude(bearing_gap))

def magnet_carrier():
    c = cq.Workplane("YZ").circle(magnet_carrier_od/2).extrude(magnet_carrier_len)
    bore = cq.Workplane("YZ").circle((shaft_d+0.2)/2).extrude(magnet_carrier_len+0.5)
    c = c.cut(bore)
    pocket = (cq.Workplane("YZ", origin=(magnet_carrier_len-magnet_pocket_depth,0,0))
              .circle(magnet_pocket_d/2).extrude(magnet_pocket_depth+0.2))
    c = c.cut(pocket)
    seth = (cq.Workplane("XZ", origin=(magnet_carrier_len/2,0,0))
            .circle(3.2/2).extrude(20, both=True))
    c = c.cut(seth)
    return c

arm = arm_clean()
pend = pendulum_clean()
carrier = magnet_carrier()
inner_spacer = bearing_inner_spacer()

outdir = "/mnt/data/rip_v2"
exporters.export(arm, f"{outdir}/arm_v2_clean.step")
exporters.export(arm, f"{outdir}/arm_v2_clean.stl")
exporters.export(pend, f"{outdir}/pendulum_v2_clean.step")
exporters.export(pend, f"{outdir}/pendulum_v2_clean.stl")
exporters.export(carrier, f"{outdir}/magnet_carrier_v2.step")
exporters.export(carrier, f"{outdir}/magnet_carrier_v2.stl")
exporters.export(inner_spacer, f"{outdir}/bearing_inner_spacer_v2.step")
exporters.export(inner_spacer, f"{outdir}/bearing_inner_spacer_v2.stl")

# Assembly preview in one STEP coordinate system.
# Pendulum is rotated so its original Y-axis pivot becomes X-axis.
# Back face (original Y=14) is placed at x=60.
pend_assy = pend.rotate((0,0,0),(0,0,1),-90).translate((46,0,0))
carrier_assy = carrier.rotate((0,0,0),(0,1,0),90).translate((60,0,0))
# Bearings as display solids, not interference-fit bodies.
def bearing(cx):
    return cq.Workplane("YZ", origin=(cx,0,0)).circle(bearing_od/2).circle(bearing_id/2).extrude(bearing_width)

b1=bearing(bearing1_x); b2=bearing(bearing2_x)
sp_assy = inner_spacer.translate((bearing1_x + bearing_width,0,0))
assembly = cq.Compound.makeCompound([
    arm.val(), pend_assy.val(), carrier_assy.val(), b1.val(), b2.val(), sp_assy.val()
])
# Compound export is useful as a placement/checking file.
exporters.export(cq.Workplane(obj=assembly), f"{outdir}/assembly_preview_v2.step")
exporters.export(cq.Workplane(obj=assembly), f"{outdir}/assembly_preview_v2.stl")

print('Exported V2 CAD files.')
