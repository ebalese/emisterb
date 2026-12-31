"""Runs inside Blender: renders a list of primitive scenes to transparent PNGs.

Args after "--": scenes.json out_dir first last samples
"""
import json, math, sys
from functools import lru_cache
import bmesh
import bpy
from mathutils import Vector

src, out, first, last, samples = sys.argv[sys.argv.index("--") + 1:]
frames = json.load(open(src))
DIST = 40.0  # as in draw.py

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = int(samples)
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.compression = 15
scene.view_settings.view_transform = "Standard"

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.52, 0.58, 0.72, 1)
bg.inputs["Strength"].default_value = 0.55

for name, energy, rot, colour in (("key", 2.4, (50, 0, -38), (1, 0.96, 0.9)),
                                  ("rim", 1.6, (115, 0, 130), (0.65, 0.85, 1.0))):
    light = bpy.data.lights.new(name, "SUN")
    light.energy, light.color, light.angle = energy, colour, 0.4
    obj = bpy.data.objects.new(name, light)
    obj.rotation_euler = [math.radians(a) for a in rot]
    scene.collection.objects.link(obj)

cam = bpy.data.cameras.new("cam")
cam.sensor_fit = "VERTICAL"
cam.angle_y = 2 * math.atan(9.6 / DIST)
camera = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(camera)
scene.camera = camera


def world_pos(p, depth=0.0):
    """Pixel position on the 1080x1920 layout to Blender space (camera looks along +Y)."""
    return Vector(((p[0] - 540) / 100, -depth, (960 - p[1]) / 100))


def linear(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


@lru_cache(maxsize=4096)
def material(rgb, glow):
    mat = bpy.data.materials.new("m")
    mat.use_nodes = True
    node = mat.node_tree.nodes["Principled BSDF"]
    colour = (*map(linear, rgb), 1)
    node.inputs["Base Color"].default_value = colour
    node.inputs["Emission Color"].default_value = colour
    node.inputs["Emission Strength"].default_value = 1.6 if glow else 0.07
    node.inputs["Roughness"].default_value = 0.42
    return mat


def icosphere(subdivisions, deform=None):
    mesh = bpy.data.meshes.new("s")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=1.0)
    if deform:
        for v in bm.verts:
            deform(v)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(None)
    return mesh


SPHERE = icosphere(4)


def add(data, mat):
    obj = bpy.data.objects.new("o", data)
    scene.collection.objects.link(obj)
    obj.material_slots[0].link = "OBJECT"
    obj.material_slots[0].material = mat
    return obj


def sphere(p, r, rgb, depth, glow=False):
    obj = add(SPHERE, material(rgb, glow))
    obj.location = world_pos(p, depth)
    obj.scale = (r / 100,) * 3


def tube(pts, radii, depths, rgb):
    curve = bpy.data.curves.new("t", "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", 1.0, 5
    curve.use_fill_caps = True
    spline = curve.splines.new("POLY")
    spline.points.add(len(pts) - 1)
    for point, p, r, d in zip(spline.points, pts, radii, depths):
        point.co = (*world_pos(p, d), 1)
        point.radius = r / 100
    curve.materials.append(None)
    add(curve, material(rgb, False))
    for i in (0, -1):  # rounded ends
        sphere(pts[i], radii[i], rgb, depths[i])


def blob(centre, outline, rgb):
    """The cell body: a sphere whose silhouette follows the 2D outline."""
    radii = [math.dist(p, centre) / 100 for p in outline]
    n = len(radii)

    def deform(v):
        angle = math.atan2(-v.co.z, v.co.x) % math.tau  # screen y points down
        x = angle / math.tau * n
        i = int(x) % n
        k = radii[i] + (radii[(i + 1) % n] - radii[i]) * (x - int(x))
        flat = math.hypot(v.co.x, v.co.z)
        bumps = 1 + 0.04 * math.sin(7 * v.co.x + 3) * math.sin(6 * v.co.z) * math.sin(5 * v.co.y + 1)
        v.co.x *= (k * flat + k * (1 - flat)) * bumps  # outline radius in the picture plane
        v.co.z *= (k * flat + k * (1 - flat)) * bumps
        v.co.y *= k * 0.62 * bumps

    obj = add(icosphere(5, deform), material(rgb, False))
    obj.location = world_pos(centre)


fixed = set(scene.collection.objects)
for n in range(int(first), int(last)):
    for obj in set(scene.collection.objects) - fixed:
        bpy.data.objects.remove(obj)
    for data in (bpy.data.curves, bpy.data.meshes):
        for item in list(data):
            if not item.users and item != SPHERE:
                data.remove(item)
    frame = frames[n] or {"cam": (0, DIST), "prims": []}
    for prim in frame["prims"]:
        kind = prim[0]
        if kind == "s":
            _, p, r, rgb, depth, glow = prim
            sphere(p, r, tuple(rgb), depth, glow)
        elif kind == "t":
            _, pts, radii, depths, rgb = prim
            tube(pts, radii, depths, tuple(rgb))
        else:
            _, centre, outline, rgb = prim
            blob(centre, outline, tuple(rgb))
    swing, dist = frame["cam"]
    camera.location = (dist * math.sin(swing), -dist * math.cos(swing), 0)
    camera.rotation_euler = (math.pi / 2, 0, swing)
    scene.render.filepath = f"{out}/{n:05d}.png"
    bpy.ops.render.render(write_still=True)
