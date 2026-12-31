"""Render the home page artwork: a metal and glass orbit sphere, as if photographed.

Run from the repository root:
    blender --background --python frontend/scripts/render_hero.py

Scene building is O(rings + beads); the time goes into rendering, O(pixels x samples).
The script prints how long the render took.
"""
import math
import time
from pathlib import Path

import bpy
from mathutils import Euler, Vector

OUT = Path(__file__).resolve().parents[1] / "src" / "assets" / "hero-sphere.webp"
# (tilt around x, turn around z) of each ring.
ORBITS = ((1.25, 0), (1.25, 1.047), (1.25, 2.094), (0.35, 0.5), (1.9, -0.55), (0.8, -1.3), (1.55, 1.75))


def material(name, colour, metallic=0.0, roughness=0.3, transmission=0.0, emission=0.0, grain=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    for key, value in (("Base Color", (*colour, 1)), ("Metallic", metallic), ("Roughness", roughness),
                       ("Transmission Weight", transmission), ("Emission Color", (*colour, 1)),
                       ("Emission Strength", emission)):
        shader.inputs[key].default_value = value
    if grain:  # Fine surface wear, so highlights break up as they do on real metal.
        noise, bump = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeBump")
        noise.inputs["Scale"].default_value = 140
        noise.inputs["Detail"].default_value = 6
        bump.inputs["Strength"].default_value = grain
        bump.inputs["Distance"].default_value = 0.02
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return mat


def mottle(mat, socket, scale, low, high):
    """Vary one shader input unevenly, so the surface does not look moulded."""
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    noise, ramp = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeMapRange")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 8
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.35, 0.65
    ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = low, high
    links.new(noise.outputs["Fac"], ramp.inputs["Value"])
    links.new(ramp.outputs["Result"], nodes["Principled BSDF"].inputs[socket])


def add(mat, smooth=True):
    obj = bpy.context.object
    obj.data.materials.append(mat)
    if smooth:
        bpy.ops.object.shade_smooth()
    return obj


def sphere(radius, location, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=location, segments=64, ring_count=32)
    return add(mat)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    teal = material("teal metal", (0.07, 0.42, 0.38), metallic=1, roughness=0.25, grain=0.6)
    mottle(teal, "Roughness", 9, 0.12, 0.5)
    pearl = material("frosted glass", (0.8, 0.88, 0.95), roughness=0.35, transmission=0.85, grain=0.15)
    glass = material("core glass", (0.55, 1.0, 0.92), roughness=0.08, transmission=1.0)
    light = material("core light", (0.05, 0.9, 0.7), emission=9)
    mottle(light, "Emission Strength", 22, 0.5, 9)

    for i, (tilt, turn) in enumerate(ORBITS):
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.022, major_segments=256,
                                         minor_segments=24, rotation=(tilt, 0, turn))
        add(teal)
        rotation = Euler((tilt, 0, turn))
        for k in range(3):
            angle = i * 0.9 + k * 2.1
            point = Vector((math.cos(angle), math.sin(angle), 0))
            point.rotate(rotation)
            sphere(0.035 + ((i + k) % 3) * 0.015, point, pearl)

    sphere(0.36, (0, 0, 0), glass)
    sphere(0.14, (0, 0, 0), light)


def aim(obj):
    obj.rotation_euler = (-obj.location).to_track_quat("-Z", "Y").to_euler()


def photograph():
    scene = bpy.context.scene
    camera = bpy.data.cameras.new("camera")
    camera.lens = 85
    camera.dof.use_dof = True
    camera.dof.focus_distance = 4.9
    camera.dof.aperture_fstop = 0.5  # the scene is tiny in scene units, so a low value gives a gentle blur
    obj = bpy.data.objects.new("camera", camera)
    obj.location = (0, 0, 5.6)
    scene.collection.objects.link(obj)
    scene.camera = obj

    for location, energy, size, colour in (((-3, 3, 3), 220, 2.0, (1.0, 0.95, 0.88)),
                                           ((4, 0.5, 1), 90, 3.0, (0.7, 0.82, 1.0)),
                                           ((1, -2, -3), 160, 1.0, (0.3, 1.0, 0.85))):
        lamp = bpy.data.lights.new("lamp", "AREA")
        lamp.energy, lamp.size, lamp.color = energy, size, colour
        holder = bpy.data.objects.new("lamp", lamp)
        holder.location = location
        aim(holder)
        scene.collection.objects.link(holder)

    # Narrow strip lights give the metal the sharp, uneven reflections of a photo studio.
    for location, energy, length in (((-2.5, -0.5, 4), 60, 4.0), ((3, 2.5, 2), 50, 3.0), ((-4, 0, -1), 80, 3.0)):
        lamp = bpy.data.lights.new("strip", "AREA")
        lamp.shape, lamp.size, lamp.size_y, lamp.energy = "RECTANGLE", 0.15, length, energy
        holder = bpy.data.objects.new("strip", lamp)
        holder.location = location
        aim(holder)
        scene.collection.objects.link(holder)

    world = bpy.data.worlds.new("studio")
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.09, 0.12, 0.18, 1)
    background.inputs["Strength"].default_value = 0.7
    scene.world = world

    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = 1100
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.quality = 88
    scene.render.filepath = str(OUT)


build()
photograph()
started = time.perf_counter()
bpy.ops.render.render(write_still=True)
print(f"rendered {OUT.name} in {time.perf_counter() - started:.1f} s")
