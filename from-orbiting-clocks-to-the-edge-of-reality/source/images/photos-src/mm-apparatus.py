"""Michelson-Morley 1887 apparatus experiment — /tmp/mm/build.py.

One idempotent script: `blender -b --factory-startup --python-exit-code 1
-P /tmp/mm/build.py [-- --final]`. Preview renders small/fast;
--final renders the deliverable + saves the .blend.

Dimensions from the 1887 paper (three corroborating sources):
  stone slab 1.5 m square x 0.3 m thick (Berea sandstone);
  annular wooden float 1.5 m OD / 0.7 m ID / 0.25 m thick;
  cast-iron mercury trough with ~1 cm clearance, on a brick pier.
Layout (from the 1887 paper text + photo): argand-burner lamp at the SW
corner aiming NE; plane-parallel glass (beamsplitter) at the centre with
normal +Y, so the transmitted arm runs NE and the reflected arm SE
("light reaching diagonally from mirror to mirror"); one parallel folding
pair (dd, ee) at each east corner; recombined output leaves NW to the
telescope. One fold stage is drawn explicitly per arm (the 11 m path came
from repeated folds, noted in the figure caption, not drawn to scale).
"""
import sys

sys.path.insert(0, "/Users/louis/.local/share/muse/skills/bundled/built-in~v1/skills/blender/scripts")
import bpy_helpers as H

FINAL = "--final" in sys.argv

P = {
    "slab": 1.5,          # stone slab side (m)
    "slab_t": 0.30,       # stone slab thickness
    "float_od": 1.5,      # wooden float outside diameter
    "float_id": 0.7,      # wooden float inside diameter
    "float_t": 0.25,      # wooden float thickness
    "trough_r": 0.80,     # cast-iron trough outer radius
    "opt_z": 0.98,        # beam height above floor
    "corner": 0.55,       # corner inset from slab centre (slab half is 0.75)
    "pair_gap": 0.12,     # folding-pair plate spacing
    "plate": 0.13,        # folding-mirror glass size (photo: chunky ~15 cm)
    "bs": 0.13,           # beamsplitter glass width
    "preview_scale": 0.5,
    "preview_samples": 16,
    "final_res": (1400, 1000),
    "final_samples": 128,
}


def mats():
    stone = H.material_preset("MM_Stone", "stone", "#C9B183", scale=1.2)
    H.add_noise_variation(stone, scale=6.0, amount=0.12)
    wood = H.material_preset("MM_Wood", "wood", "#6B4A2E", scale=0.8)
    iron = H.material("MM_Iron", "#3A3A3D", roughness=0.62, metallic=0.85)
    pier = H.material_preset("MM_Pier", "stone", "#8D8578", scale=1.5)
    mercury = H.material("MM_Mercury", "#C8CCD2", roughness=0.06, metallic=1.0)
    brass = H.material_preset("MM_Brass", "brass", "#B08D3E")
    glass = H.material_preset("MM_Glass", "glass")
    mirror = H.material("MM_Mirror", "#AEB6BE", roughness=0.18, metallic=1.0)
    lamp_body = H.material("MM_LampBody", "#232326", roughness=0.6, metallic=0.3)
    beam = H.emission_material("MM_Beam", "#FFF3D6", strength=5.0)
    return dict(stone=stone, wood=wood, iron=iron, mercury=mercury,
                brass=brass, glass=glass, mirror=mirror,
                lamp_body=lamp_body, beam=beam, pier=pier)


def base(M):
    """Pier, trough, mercury, float, slab. Floor top of slab lands at z=0.90."""
    pier = H.add_cylinder("Pier", radius=0.62, depth=0.35,
                          location=(0, 0, 0.175), vertices=8, mat=M["pier"])
    pan = H.add_cylinder("TroughPan", radius=P["trough_r"], depth=0.10,
                         location=(0, 0, 0.40), mat=M["iron"])
    rim = H.add_torus("TroughRim", major=0.78, minor=0.03,
                      location=(0, 0, 0.47), mat=M["iron"])
    merc = H.add_cylinder("Mercury", radius=0.765, depth=0.02,
                          location=(0, 0, 0.46), mat=M["mercury"])
    ring = H.add_cylinder("FloatOuter", radius=P["float_od"] / 2,
                          depth=P["float_t"], location=(0, 0, 0.50),
                          mat=M["wood"])
    hole = H.add_cylinder("FloatHole", radius=P["float_id"] / 2,
                          depth=P["float_t"] + 0.02, location=(0, 0, 0.50))
    H.boolean(ring, hole, "DIFFERENCE")
    H.apply_modifiers(ring)
    ring.name = "FloatRing"
    slab = H.add_box("Slab", size=(P["slab"], P["slab"], P["slab_t"]),
                     location=(0, 0, 0.60 + P["slab_t"] / 2),
                     bevel=0.008, mat=M["stone"])
    return [pier, pan, rim, merc, ring, slab]


def post(name, x, y, M, h=0.08, r=0.012):
    """Dark-iron post + foot disc from slab top (z=0.90) up to optic height."""
    foot = H.add_cylinder(name + "_Foot", radius=0.035, depth=0.008,
                          location=(x, y, 0.904), mat=M["iron"])
    stem = H.add_cylinder(name + "_Stem", radius=r, depth=h,
                          location=(x, y, 0.908 + h / 2), mat=M["iron"])
    return [foot, stem]


def mirror_plate(name, x, y, rot_z, M):
    """One folding mirror: glass plate held in a dark-iron casting on a post,
    with two adjusting screws (1887 paper: "screws in the castings which held
    the mirrors, against which they were pressed by springs"). Thin axis is X,
    so rot_z=45 faces a NE beam and rot_z=-45 a SE beam."""
    parts = post(name, x, y, M)
    z = P["opt_z"]
    plate = H.add_box(name + "_Glass", size=(0.006, P["plate"], P["plate"]),
                      location=(x, y, z), rotation=(0, 0, rot_z),
                      bevel=0.002, mat=M["mirror"])
    casting = H.add_box(name + "_Casting",
                        size=(0.012, P["plate"] + 0.012, P["plate"] + 0.012),
                        location=(x, y, z), rotation=(0, 0, rot_z),
                        mat=M["iron"])
    casting.location.z -= 0.008
    knob1 = H.add_cylinder(name + "_Knob1", radius=0.008, depth=0.02,
                           location=(x + 0.03, y, z - 0.06), mat=M["iron"])
    knob2 = H.add_cylinder(name + "_Knob2", radius=0.008, depth=0.02,
                           location=(x - 0.03, y, z - 0.06), mat=M["iron"])
    return parts + [plate, casting, knob1, knob2]


def fold_pair(name, cx, cy, ux, uy, M):
    """Two parallel plates across a P['pair_gap'] gap along (ux, uy); the arm
    folds between them. These are the paper's dd / ee mirror pairs."""
    objs = []
    rot = 45 if ux * uy > 0 else -45
    for s in (-1, +1):
        x = cx + s * P["pair_gap"] / 2 * ux
        y = cy + s * P["pair_gap"] / 2 * uy
        objs += mirror_plate(f"{name}{s:+d}", x, y, rot, M)
    return objs


def yawed_cylinder(name, radius, depth, location, yaw_deg, M):
    """Horizontal cylinder whose axis lies in the XY plane at yaw_deg from +X.
    (Avoids Euler-order guessing: the axis is set explicitly.)"""
    import math
    import bpy
    from mathutils import Euler
    obj = H.add_cylinder(name, radius=radius, depth=depth,
                         location=location, mat=M)
    obj.rotation_euler = Euler((0, math.radians(90), math.radians(yaw_deg)),
                               'ZYX')
    bpy.context.view_layer.update()
    return obj


def optics(M):
    u = 0.7071  # 1/sqrt(2): diagonal arm direction
    z = P["opt_z"]
    c = P["corner"]
    objs = []
    # beamsplitter: plane-parallel glass at centre, normal +Y, so the
    # transmitted arm leaves NE and the reflected arm SE
    bs = H.add_box("Beamsplitter", size=(P["bs"], 0.003, 0.09),
                   location=(0, 0, z), bevel=0.001, mat=M["glass"])
    objs += post("BS", 0, 0, M) + [bs]
    # compensating plate, parallel to BS, in the transmitted (NE) arm
    comp = H.add_box("Compensator", size=(0.09, 0.002, 0.07),
                     location=(0.16, 0.145, z), mat=M["glass"])
    objs += post("CP", 0.16, 0.145, M) + [comp]
    # folding pairs at the east corners: the paper's dd (NE) and ee (SE)
    objs += fold_pair("NE", c - 0.09, c - 0.09, u, u, M)
    objs += fold_pair("SE", c - 0.09, -(c - 0.09), u, -u, M)
    # telescope: brass tube at the NW corner, aimed SE at the centre
    objs += post("Tel", -0.46, 0.46, M, h=0.10, r=0.016)
    tube = yawed_cylinder("Telescope", 0.045, 0.32, (-0.46, 0.46, z),
                          -45, M["brass"])
    eye = yawed_cylinder("Eyepiece", 0.022, 0.05, (-0.573, 0.573, z),
                         -45, M["brass"])
    objs += [tube, eye]
    # lamp: argand burner housing at the SW corner + lens barrel aimed NE
    housing = H.add_box("LampHousing", size=(0.16, 0.16, 0.17),
                        location=(-0.57, -0.57, 0.985),
                        mat=M["lamp_body"])
    barrel = H.add_tube("LampBarrel", [(-0.51, -0.51, z), (-0.36, -0.36, z)],
                        radius=0.034, mat=M["brass"])
    face = H.add_box("LampFace", size=(0.004, 0.055, 0.055),
                     location=(-0.365, -0.365, z), rotation=(0, 0, 45),
                     mat=H.emission_material("MM_LampGlow", "#FFD9A0", 6.0))
    foot = H.add_box("LampFoot", size=(0.19, 0.19, 0.012),
                     location=(-0.57, -0.57, 0.906), mat=M["iron"])
    objs += [housing, barrel, face, foot]
    return objs


def beams(M):
    """One tube per straight segment. Each arm runs out, kinks once between
    its folding pair, and returns: one fold stage drawn explicitly per arm
    (the 11 m path came from repeated folds; the caption says so)."""
    z = P["opt_z"]
    segs = [
        [(-0.35, -0.35, z), (0, 0, z)],            # lamp -> beamsplitter
        [(0, 0, z), (0.4388, 0.3964, z)],          # BS -> NE near plate (SE edge)
        [(0.4388, 0.3964, z), (0.4812, 0.5236, z)],  # fold to far plate
        [(0.4812, 0.5236, z), (0, 0, z)],         # back to BS (clears near plate)
        [(0, 0, z), (0.4388, -0.3964, z)],        # BS -> SE near plate
        [(0.4388, -0.3964, z), (0.4812, -0.5236, z)],  # fold to far plate
        [(0.4812, -0.5236, z), (0, 0, z)],        # back to BS
        [(0, 0, z), (-0.347, 0.347, z)],           # BS -> telescope mouth
    ]
    out = []
    for i, pts in enumerate(segs):
        out.append(H.add_tube(f"Beam{i}", pts, radius=0.006, mat=M["beam"]))
    return out


def main():
    H.reset_scene()
    M = mats()
    apparatus = base(M) + optics(M)
    beams(M)
    import bpy
    cam = bpy.data.cameras.new("Cam")
    cam.lens = 60
    cam_obj = bpy.data.objects.new("Cam", cam)
    bpy.context.scene.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj
    H.frame_objects(cam_obj, apparatus, azimuth=35, elevation=30, margin=1.08)
    H.studio_lighting(target=apparatus, contrast=0.65, softness=0.5)
    if FINAL:
        H.set_render(resolution=P["final_res"], samples=P["final_samples"],
                     view_transform="Khronos PBR Neutral")
        H.render_still("/tmp/mm/render_final.png", background="#FFFFFF")
        H.save_blend("/tmp/mm/mm.blend")
    else:
        H.set_render(resolution=(700, 500), samples=P["preview_samples"],
                     view_transform="Khronos PBR Neutral")
        H.render_still("/tmp/mm/render_preview.png", background="#FFFFFF")
    H.report()


main()
