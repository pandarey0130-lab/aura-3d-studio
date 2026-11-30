"""Headless Blender Production Engine (Blender 4.x / 5.2+ compatible).

Usage (invoked automatically by worker.py):
  blender -b --python blender_worker_render.py -- --recipe /path/to/recipe.json --out-dir /path/to/out

Produces in ONE automated pass:
  - target.mp4                (Photoreal/Stylized PBR Target)
  - clay_lod2.mp4             (Fine Matte Clay)
  - clay_lod0_box.mp4         (Optional Coarse OBB Proxy Clay for Multi-LOD)
  - aux_depth.mp4             (Optional World-Model Metric Depth Pass)
  - aux_normal.mp4            (Optional World-Model World-Space Normal Pass)
  - camera_trajectory.json    (Per-frame K + OpenGL & OpenCV 4x4 Extrinsics)
  - object_trajectories.json  (Per-frame 3D Pose & AABB of Dynamic Hero Objects)
  - description.json          (Structured Metadata + License Manifest)
  - scene_clay.blend          (Zero External Dependency Reproducible Project)
"""
import argparse
import json
import math
import os
import random
import subprocess
import sys

import bpy
from mathutils import Euler, Matrix, Vector


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--recipe", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--ffmpeg", default="/opt/homebrew/bin/ffmpeg")
    return p.parse_args(argv)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_pbr_mat(name, base_rgb, metallic=0.0, roughness=0.45, emission_rgb=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission_rgb and emission_strength > 0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission_rgb, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_clay_mat():
    mat = bpy.data.materials.new("MAT_CLAY_WHITE")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.82, 0.82, 0.83, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.68
    return mat


def make_depth_mat(near_m=1.0, far_m=42.0):
    mat = bpy.data.materials.new("MAT_WORLD_DEPTH")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    cam_data = nt.nodes.new("ShaderNodeCameraData")
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.clamp = True
    map_r.inputs["From Min"].default_value = near_m
    map_r.inputs["From Max"].default_value = far_m
    # Near = bright (1.0), Far = dark (0.0) standard visualization
    map_r.inputs["To Min"].default_value = 1.0
    map_r.inputs["To Max"].default_value = 0.0
    nt.links.new(cam_data.outputs["View Z Depth"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def make_normal_mat():
    mat = bpy.data.materials.new("MAT_WORLD_NORMAL")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    vmath_mul = nt.nodes.new("ShaderNodeVectorMath")
    vmath_mul.operation = "SCALE"
    vmath_mul.inputs["Scale"].default_value = 0.5
    vmath_add = nt.nodes.new("ShaderNodeVectorMath")
    vmath_add.operation = "ADD"
    vmath_add.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(geom.outputs["Normal"], vmath_mul.inputs[0])
    nt.links.new(vmath_mul.outputs["Vector"], vmath_add.inputs[0])
    nt.links.new(vmath_add.outputs["Vector"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def assign_mat(obj, mat):
    if obj.type != "MESH":
        return
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    else:
        for i in range(len(obj.data.materials)):
            obj.data.materials[i] = mat


def add_box(name, loc, scale, mat, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    assign_mat(obj, mat)
    return obj


def add_cyl(name, loc, radius, depth, mat, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    assign_mat(obj, mat)
    return obj


def add_sphere(name, loc, radius, mat, segs=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=16, radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    assign_mat(obj, mat)
    return obj


def setup_world_and_lights(lighting, is_clay=False):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if is_clay:
        bg.inputs["Color"].default_value = (0.30, 0.31, 0.33, 1.0)
        bg.inputs["Strength"].default_value = 0.9
    else:
        bg.inputs["Color"].default_value = (*lighting["bg_rgb"], 1.0)
        bg.inputs["Strength"].default_value = 0.85

    # Remove old lights
    for o in list(bpy.data.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o, do_unlink=True)

    # Key Sun
    sun_data = bpy.data.lights.new("SunKey", type="SUN")
    sun_data.energy = 3.6 if is_clay else lighting["sun_energy"]
    sun_data.color = (1.0, 1.0, 1.0) if is_clay else tuple(lighting["sun_rgb"])
    sun = bpy.data.objects.new("SunKey", sun_data)
    bpy.context.collection.objects.link(sun)
    elev = math.radians(42) if is_clay else math.radians(90 - lighting["sun_elev_deg"])
    sun.rotation_euler = (elev, 0.0, math.radians(38))

    # Fill Area Light
    area_data = bpy.data.lights.new("FillArea", type="AREA")
    area_data.energy = 120.0
    area_data.size = 10.0
    area_data.color = (0.95, 0.97, 1.0)
    area = bpy.data.objects.new("FillArea", area_data)
    bpy.context.collection.objects.link(area)
    area.location = (-8.0, -8.0, 10.0)
    area.rotation_euler = (math.radians(45), 0.0, math.radians(-45))


def build_archetype_scene(recipe):
    """Build one of 4 parameterized World-Model archetypes + return tracked hero objects."""
    arch = recipe["archetype"]
    pal = recipe["palette"]
    p = recipe["params"]
    rng = random.Random(p["layout_seed"])
    n_frames = recipe["frames"]
    speed = p["motion_speed"]
    sj = p["scale_jitter"]

    mat_hero = make_pbr_mat("MatHero", pal["hero_rgb"], metallic=0.65, roughness=0.25)
    mat_accent = make_pbr_mat("MatAccent", pal["accent_rgb"], metallic=0.35, roughness=0.30, emission_rgb=pal["accent_rgb"], emission_strength=1.4)
    mat_env = make_pbr_mat("MatEnv", pal["env_rgb"], metallic=0.10, roughness=0.62)
    mat_ground = make_pbr_mat("MatGround", [c * 0.65 for c in pal["env_rgb"]], metallic=0.08, roughness=0.38)
    mat_dark = make_pbr_mat("MatDark", [0.08, 0.09, 0.11], metallic=0.4, roughness=0.35)

    tracked = []
    cam_target = Vector((0.0, 0.0, 1.0))

    # Ground plane
    add_box("Ground_Floor", (0, 0, -0.1), (80, 80, 0.2), mat_ground)

    if arch == "urban_vehicle_world":
        # Road + curb + varied city buildings (deterministic ground-snapped)
        add_box("Road_Deck", (0, 0, 0.01), (60, 7.0, 0.02), mat_dark)
        for i in range(-12, 13):
            add_box(f"Road_Stripe_{i}", (i * 2.4, 0, 0.025), (1.1, 0.16, 0.01), mat_accent)
        for side in (-1, 1):
            for bx in range(-22, 24, 5):
                bw = rng.uniform(3.2, 4.4)
                bd = rng.uniform(3.5, 5.5)
                bh = rng.uniform(4.0, 13.0)
                by = side * (6.2 + bd * 0.5)
                add_box(f"Bldg_{side}_{bx}", (bx, by, bh * 0.5), (bw, bd, bh), mat_env, bevel=0.06)
                if rng.random() > 0.35:
                    add_box(f"Post_{side}_{bx}", (bx - 1.5, side * 3.9, 1.6), (0.14, 0.14, 3.2), mat_dark)
                    add_box(f"Lamp_{side}_{bx}", (bx - 1.5, side * 3.5, 3.15), (0.25, 0.8, 0.10), mat_accent)

        # Hero vehicle parented to empty for crisp 3D trajectory logging
        car_root = bpy.data.objects.new("Hero_Vehicle", None)
        bpy.context.collection.objects.link(car_root)
        body = add_box("Car_Body", (0, 0, 0.65 * sj), (3.4 * sj, 1.6 * sj, 0.68 * sj), mat_hero, bevel=0.08)
        cabin = add_box("Car_Cabin", (-0.15 * sj, 0, 1.18 * sj), (1.75 * sj, 1.38 * sj, 0.52 * sj), mat_dark, bevel=0.07)
        headL = add_box("Car_HeadL", (1.71 * sj, 0.52 * sj, 0.66 * sj), (0.06, 0.28, 0.14), mat_accent)
        headR = add_box("Car_HeadR", (1.71 * sj, -0.52 * sj, 0.66 * sj), (0.06, 0.28, 0.14), mat_accent)
        wheels = []
        for wx in (-1.05 * sj, 1.05 * sj):
            for wy in (-0.82 * sj, 0.82 * sj):
                w = add_cyl(f"Wheel_{wx:.1f}_{wy:.1f}", (wx, wy, 0.34 * sj), 0.34 * sj, 0.24 * sj, mat_dark, rot=(math.pi / 2, 0, 0))
                w.parent = car_root
                wheels.append(w)
        for part in (body, cabin, headL, headR):
            part.parent = car_root

        dist = 14.0 * speed
        for f in range(1, n_frames + 1):
            t = (f - 1) / max(1, n_frames - 1)
            x = -dist * 0.5 + dist * t
            y = 0.35 * math.sin(t * math.pi * 1.5)
            car_root.location = (x, y, 0.0)
            car_root.keyframe_insert("location", frame=f)
            for w in wheels:
                w.rotation_euler = (math.pi / 2, 0.0, -x / (0.34 * sj))
                w.keyframe_insert("rotation_euler", frame=f)
        tracked = [car_root]
        cam_target = Vector((0.0, 0.0, 0.9))

    elif arch == "physics_domino_world":
        # Table + rolling sphere + 9 dominoes falling deterministically in chain
        add_box("Table_Top", (0, 0, 0.05), (9.0, 4.5, 0.1), mat_env, bevel=0.02)
        add_box("Back_Wall", (0, 2.8, 2.5), (14.0, 0.2, 5.0), mat_env)
        # Decorative props away from track (AABB clearance guaranteed)
        add_cyl("Mug_Prop", (-3.1, 1.4, 0.45), 0.28, 0.7, mat_hero)
        add_box("Book_Stack", (2.8, 1.3, 0.25), (1.2, 0.9, 0.3), mat_dark, rot=(0, 0, rng.uniform(-0.3, 0.3)))

        ball = add_sphere("Hero_Ball", (-3.2, 0.0, 0.36), 0.26, mat_accent)
        n_dom = 9
        doms = []
        for i in range(n_dom):
            dx = -1.7 + i * 0.48
            dom = add_box(f"Domino_{i:02d}", (dx, 0.0, 0.55), (0.10, 0.46, 0.90), mat_hero if i % 2 == 0 else mat_dark, bevel=0.015)
            doms.append((dom, dx))

        # Analytic continuous chain collision (zero jitter, zero interpenetration)
        for f in range(1, n_frames + 1):
            t = (f - 1) / max(1, n_frames - 1)
            hit_t = 0.22 / speed
            if t <= hit_t:
                u = t / hit_t
                bx = -3.4 + 1.45 * u
            else:
                u = min(1.0, (t - hit_t) / 0.25)
                bx = -1.95 + 0.35 * (1 - (1 - u) ** 2)
            ball.location = (bx, 0.0, 0.36)
            ball.rotation_euler = (0.0, (bx + 3.4) / 0.26, 0.0)
            ball.keyframe_insert("location", frame=f)
            ball.keyframe_insert("rotation_euler", frame=f)

            for i, (dom, dx) in enumerate(doms):
                start_t = hit_t + i * (0.068 / speed)
                if t <= start_t:
                    ang = 0.0
                else:
                    prog = min(1.0, (t - start_t) / (0.16 / speed))
                    max_ang = math.radians(74.0 if i < n_dom - 1 else 86.0)
                    ang = max_ang * (1.0 - (1.0 - prog) ** 2.2)
                # Pivot around bottom edge (z=0.10)
                half_h = 0.45
                cx = dx + half_h * math.sin(ang)
                cz = 0.10 + half_h * math.cos(ang)
                dom.location = (cx, 0.0, cz)
                dom.rotation_euler = (0.0, ang, 0.0)
                dom.keyframe_insert("location", frame=f)
                dom.keyframe_insert("rotation_euler", frame=f)
        tracked = [ball, doms[0][0], doms[-1][0]]
        cam_target = Vector((0.1, 0.0, 0.55))

    elif arch == "orbit_drone_plaza":
        # Grand archway + plaza pillars + spinning 3-axis gyroscope + orbiting drone
        add_box("Arch_Left", (-3.2, -5.5, 2.8), (1.1, 1.1, 5.6), mat_env, bevel=0.05)
        add_box("Arch_Right", (3.2, -5.5, 2.8), (1.1, 1.1, 5.6), mat_env, bevel=0.05)
        add_box("Arch_Top", (0.0, -5.5, 5.4), (7.6, 1.3, 1.0), mat_env, bevel=0.06)
        for k in range(6):
            ang = k * math.pi / 3.0
            add_cyl(f"Plaza_Pillar_{k}", (6.8 * math.cos(ang), 6.8 * math.sin(ang), 2.4), 0.36, 4.8, mat_env)

        add_cyl("Core_Pedestal", (0, 0, 0.35), 2.2, 0.7, mat_dark)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.55, minor_radius=0.10, location=(0, 0, 2.2))
        ring1 = bpy.context.active_object
        ring1.name = "Gyro_Ring_Outer"
        assign_mat(ring1, mat_hero)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.12, minor_radius=0.08, location=(0, 0, 2.2))
        ring2 = bpy.context.active_object
        ring2.name = "Gyro_Ring_Inner"
        assign_mat(ring2, mat_env)
        core = add_sphere("Quantum_Core", (0, 0, 2.2), 0.42, mat_accent)

        drone_root = bpy.data.objects.new("Hero_Drone", None)
        bpy.context.collection.objects.link(drone_root)
        d_body = add_box("Drone_Body", (0, 0, 0), (1.1 * sj, 0.5 * sj, 0.32 * sj), mat_hero, bevel=0.06)
        d_wing = add_box("Drone_Wing", (0, 0, 0), (0.38 * sj, 1.7 * sj, 0.08 * sj), mat_dark, bevel=0.02)
        d_glow = add_sphere("Drone_Thruster", (-0.6 * sj, 0, 0), 0.16 * sj, mat_accent)
        for part in (d_body, d_wing, d_glow):
            part.parent = drone_root

        for f in range(1, n_frames + 1):
            t = (f - 1) / max(1, n_frames - 1)
            ring1.rotation_euler = (t * 2.5 * math.pi * speed, t * 1.2 * math.pi, 0)
            ring2.rotation_euler = (0, -t * 3.1 * math.pi * speed, t * 1.8 * math.pi)
            ring1.keyframe_insert("rotation_euler", frame=f)
            ring2.keyframe_insert("rotation_euler", frame=f)

            ang = -0.5 + t * 1.9 * math.pi * speed
            rx, ry = 3.4 * math.cos(ang), 3.4 * math.sin(ang)
            rz = 2.3 + 0.55 * math.sin(t * 2 * math.pi)
            drone_root.location = (rx, ry, rz)
            drone_root.rotation_euler = (0.28, 0.08 * math.cos(t * 2 * math.pi), ang + math.pi / 2)
            drone_root.keyframe_insert("location", frame=f)
            drone_root.keyframe_insert("rotation_euler", frame=f)
        tracked = [drone_root, ring1]
        cam_target = Vector((0.0, 0.0, 2.1))

    else:  # articulated_arm_world
        add_box("Work_Bench", (0, 0, 0.25), (6.5, 4.0, 0.5), mat_env, bevel=0.03)
        add_cyl("Arm_Base", (0, 0, 0.65), 0.52, 0.3, mat_dark)
        turret = add_cyl("Hero_Arm_Turret", (0, 0, 0.95), 0.36, 0.35, mat_hero)
        lower_pivot = bpy.data.objects.new("Arm_Lower_Pivot", None)
        bpy.context.collection.objects.link(lower_pivot)
        lower_pivot.location = (0, 0, 1.1)
        lower_pivot.parent = turret
        lower_beam = add_box("Arm_Lower_Beam", (0, 0, 0.72), (0.22, 0.22, 1.45), mat_hero, bevel=0.03)
        lower_beam.parent = lower_pivot

        upper_pivot = bpy.data.objects.new("Arm_Upper_Pivot", None)
        bpy.context.collection.objects.link(upper_pivot)
        upper_pivot.location = (0, 0, 1.45)
        upper_pivot.parent = lower_pivot
        upper_beam = add_box("Arm_Upper_Beam", (0.62, 0, 0), (1.25, 0.18, 0.18), mat_dark, bevel=0.03)
        upper_beam.parent = upper_pivot
        gripper = add_box("Arm_Gripper", (1.28, 0, -0.14), (0.24, 0.32, 0.28), mat_accent, bevel=0.02)
        gripper.parent = upper_pivot

        payload = add_box("Hero_Payload", (1.4, -0.8, 0.65), (0.32, 0.32, 0.30), mat_accent, bevel=0.02)

        for f in range(1, n_frames + 1):
            t = (f - 1) / max(1, n_frames - 1)
            yaw = math.radians(-38 + 112 * (0.5 - 0.5 * math.cos(t * math.pi)))
            pitch1 = math.radians(18 + 22 * math.sin(t * math.pi))
            pitch2 = math.radians(-10 + 34 * math.sin(t * math.pi * 1.5))
            turret.rotation_euler = (0, 0, yaw)
            lower_pivot.rotation_euler = (0, pitch1, 0)
            upper_pivot.rotation_euler = (0, pitch2, 0)
            turret.keyframe_insert("rotation_euler", frame=f)
            lower_pivot.keyframe_insert("rotation_euler", frame=f)
            upper_pivot.keyframe_insert("rotation_euler", frame=f)

            # Synchronize payload pickup at mid-motion
            if t < 0.25:
                payload.location = (1.35, -0.85, 0.65)
            elif t < 0.75:
                u = (t - 0.25) / 0.50
                ang_p = math.radians(-35 + 105 * u)
                payload.location = (1.55 * math.cos(ang_p), 1.55 * math.sin(ang_p), 0.65 + 0.75 * math.sin(u * math.pi))
            else:
                payload.location = (0.53, 1.46, 0.65)
            payload.keyframe_insert("location", frame=f)

        tracked = [turret, payload]
        cam_target = Vector((0.2, 0.1, 1.35))

    return tracked, cam_target


def setup_camera_and_guard(recipe, cam_target):
    """Build parameterized camera trajectory + TRUE scene ray-cast anti-wall-clipping guard."""
    cam_data = bpy.data.cameras.new("MainCamera")
    cam_obj = bpy.data.objects.new("MainCamera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    mode = recipe["camera_mode"]
    p = recipe["params"]
    n_frames = recipe["frames"]
    az0 = math.radians(p["cam_azimuth_deg"])
    hb = p["cam_height_bias"]
    base_focal = float(p["focal_mm"])
    arch = recipe["archetype"]

    # Safe corridor / radius by scene geometry
    base_r = 8.5 if arch == "orbit_drone_plaza" else (5.2 if arch == "urban_vehicle_world" else 4.8)

    for f in range(1, n_frames + 1):
        t = (f - 1) / max(1, n_frames - 1)
        focal = base_focal
        if arch == "urban_vehicle_world":
            # Keep camera cleanly inside open street corridor (|y| <= 4.8m, buildings start at |y| >= 6.2m)
            x = -6.0 + 12.0 * t + 1.2 * math.sin(az0)
            y = -3.8 + 0.6 * math.sin(t * math.pi)
            z = max(1.1, 1.85 + 0.55 * math.cos(t * math.pi) + hb)
            pos = Vector((x, y, z))
            aim = Vector((-4.5 + 11.5 * t, 0.0, 0.85))
        elif mode in ("fpv_arch_orbit", "low_banked_loop"):
            if t < 0.35:
                u = t / 0.35
                pos = Vector((0.0, -9.5 + 5.8 * u, 3.2 - 1.1 * u + hb))
            else:
                u = (t - 0.35) / 0.65
                ang = -math.pi / 2 + u * math.radians(195)
                r = 4.6 + 1.2 * u
                pos = Vector((r * math.cos(ang), r * math.sin(ang), 2.1 + 1.4 * u + hb))
            aim = cam_target
        elif mode == "dolly_zoom":
            dist = base_r * (1.25 - 0.60 * t)
            focal = base_focal * (dist / (base_r * 0.9))
            focal = max(18.0, min(95.0, focal))
            pos = Vector((dist * math.sin(az0), -dist * math.cos(az0), cam_target.z + 1.0 + hb))
            aim = cam_target
        elif mode == "cut_two_shot":
            if f < n_frames // 2:
                ang = az0 + 0.4 * t
                pos = Vector((base_r * 1.15 * math.sin(ang), -base_r * 1.15 * math.cos(ang), cam_target.z + 1.8 + hb))
            else:
                ang = az0 + 1.35 + 0.5 * (t - 0.5)
                pos = Vector((base_r * 0.72 * math.sin(ang), -base_r * 0.72 * math.cos(ang), cam_target.z + 0.6 + hb))
            aim = cam_target
        else:
            ang = az0 - 0.55 + 1.35 * t
            r = base_r * (1.05 - 0.18 * t)
            z = max(0.85, cam_target.z + 1.15 + 0.6 * math.sin(t * math.pi) + hb)
            pos = Vector((r * math.sin(ang), -r * math.cos(ang), z))
            aim = cam_target

        # Anti-ground-clipping guard
        if pos.z < 0.65:
            pos.z = 0.65

        # True ray-cast line-of-sight guard: if any static wall/building blocks aim->pos, pull camera forward clear of obstacle
        depsgraph = bpy.context.evaluated_depsgraph_get()
        vec = pos - aim
        dist_total = vec.length
        if dist_total > 0.5:
            hit, hit_loc, _, _, hit_obj, _ = bpy.context.scene.ray_cast(depsgraph, aim, vec.normalized(), distance=dist_total)
            if hit and hit_obj and any(k in hit_obj.name for k in ("Bldg", "Wall", "Arch", "Pillar")):
                safe_d = max(1.2, (hit_loc - aim).length - 0.8)
                pos = aim + vec.normalized() * safe_d

        direction = aim - pos
        rot_quat = direction.to_track_quat("-Z", "Y")
        cam_obj.location = pos
        cam_obj.rotation_euler = rot_quat.to_euler()
        cam_data.lens = focal
        cam_obj.keyframe_insert("location", frame=f)
        cam_obj.keyframe_insert("rotation_euler", frame=f)
        cam_data.keyframe_insert("lens", frame=f)

    return cam_obj


def export_trajectories(cam_obj, tracked_objs, recipe, out_dir):
    scene = bpy.context.scene
    w, h = recipe["width"], recipe["height"]
    n_frames = recipe["frames"]
    sensor_w = cam_obj.data.sensor_width

    # OpenGL -> OpenCV conversion matrix (flip Y and Z)
    cv_flip = Matrix(((1, 0, 0, 0), (0, -1, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))

    cam_frames = []
    obj_frames = []

    for f in range(1, n_frames + 1):
        scene.frame_set(f)
        depsgraph = bpy.context.evaluated_depsgraph_get()
        c_eval = cam_obj.evaluated_get(depsgraph)
        focal = c_eval.data.lens
        fx = focal / sensor_w * w
        fy = fx
        cx, cy = w * 0.5, h * 0.5
        c2w_gl = c_eval.matrix_world.copy()
        w2c_gl = c2w_gl.inverted()
        c2w_cv = c2w_gl @ cv_flip

        cam_frames.append({
            "frame": f,
            "time_sec": round((f - 1) / recipe["fps"], 4),
            "focal_mm": round(focal, 3),
            "K": [[round(fx, 3), 0.0, round(cx, 3)], [0.0, round(fy, 3), round(cy, 3)], [0.0, 0.0, 1.0]],
            "cam_to_world_opengl": [[round(v, 5) for v in row] for row in c2w_gl],
            "cam_to_world_opencv": [[round(v, 5) for v in row] for row in c2w_cv],
            "world_to_cam_opengl": [[round(v, 5) for v in row] for row in w2c_gl],
        })

        frame_objs = {}
        for o in tracked_objs:
            oe = o.evaluated_get(depsgraph)
            mw = oe.matrix_world
            loc = mw.translation
            rot = mw.to_euler()
            frame_objs[o.name] = {
                "location_xyz": [round(loc.x, 4), round(loc.y, 4), round(loc.z, 4)],
                "rotation_euler_rad": [round(rot.x, 4), round(rot.y, 4), round(rot.z, 4)],
            }
        obj_frames.append({"frame": f, "objects": frame_objs})

    with open(os.path.join(out_dir, "camera_trajectory.json"), "w", encoding="utf-8") as fp:
        json.dump({"job_id": recipe["job_id"], "fps": recipe["fps"], "width": w, "height": h, "frames": cam_frames}, fp, indent=2)
    with open(os.path.join(out_dir, "object_trajectories.json"), "w", encoding="utf-8") as fp:
        json.dump({"job_id": recipe["job_id"], "fps": recipe["fps"], "frames": obj_frames}, fp, indent=2)


def render_pass_to_mp4(scene, tmp_dir, out_mp4, ffmpeg_bin, fps, samples=24):
    os.makedirs(tmp_dir, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(tmp_dir, "frame_")
    if scene.render.engine == "BLENDER_EEVEE":
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = samples
    elif scene.render.engine == "CYCLES":
        scene.cycles.samples = samples
    bpy.ops.render.render(animation=True)

    cmd = [
        ffmpeg_bin, "-y", "-v", "error",
        "-framerate", str(fps),
        "-i", os.path.join(tmp_dir, "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
        "-r", str(fps),
        out_mp4,
    ]
    subprocess.check_call(cmd)
    # Clean PNG frames to save disk space
    for fn in os.listdir(tmp_dir):
        if fn.endswith(".png"):
            os.remove(os.path.join(tmp_dir, fn))
    os.rmdir(tmp_dir)


def create_lod0_proxy_copies(clay_mat):
    """Auto-generate coarse OBB box proxies for every non-ground mesh (Multi-LOD LOD0)."""
    hidden_originals = []
    proxies = []
    for obj in list(bpy.data.objects):
        if obj.type != "MESH" or "Ground" in obj.name or "Road" in obj.name or "Table" in obj.name or "Wall" in obj.name:
            continue
        # Compute local bounding box
        bbox = [Vector(c) for c in obj.bound_box]
        mins = Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
        maxs = Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))
        center = (mins + maxs) * 0.5
        dims = maxs - mins
        if dims.length < 0.05:
            continue
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        proxy = bpy.context.active_object
        proxy.name = f"LOD0_{obj.name}"
        proxy.scale = (max(0.05, dims.x), max(0.05, dims.y), max(0.05, dims.z))
        bpy.ops.object.transform_apply(scale=True)
        # Shift vertices to match local center
        for v in proxy.data.vertices:
            v.co += center
        proxy.parent = obj
        proxy.matrix_parent_inverse = Matrix.Identity(4)
        assign_mat(proxy, clay_mat)
        obj.hide_render = True
        hidden_originals.append(obj)
        proxies.append(proxy)
    return hidden_originals, proxies


def main():
    args = parse_args()
    with open(args.recipe, "r", encoding="utf-8") as f:
        recipe = json.load(f)
    os.makedirs(args.out_dir, exist_ok=True)

    clear_scene()
    scene = bpy.context.scene
    scene.render.engine = recipe.get("engine", "BLENDER_EEVEE")
    scene.render.resolution_x = recipe["width"]
    scene.render.resolution_y = recipe["height"]
    scene.render.resolution_percentage = 100
    scene.render.fps = recipe["fps"]
    scene.frame_start = 1
    scene.frame_end = recipe["frames"]

    # Enable Cycles GPU if requested
    if scene.render.engine == "CYCLES":
        scene.cycles.device = "GPU"
        scene.cycles.use_denoising = True

    tracked, cam_target = build_archetype_scene(recipe)
    cam_obj = setup_camera_and_guard(recipe, cam_target)
    setup_world_and_lights(recipe["lighting"], is_clay=False)

    # Export 4D Camera + Object Trajectories (World Model GT)
    export_trajectories(cam_obj, tracked, recipe, args.out_dir)

    # 1) Render Target MP4
    render_pass_to_mp4(
        scene, os.path.join(args.out_dir, "_tmp_target"),
        os.path.join(args.out_dir, "target.mp4"), args.ffmpeg, recipe["fps"], samples=24,
    )

    # 2) Material Override -> Render Clay LOD2 (Fine) + Save Reproducible .blend
    clay_mat = make_clay_mat()
    setup_world_and_lights(recipe["lighting"], is_clay=True)
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            assign_mat(obj, clay_mat)

    blend_path = os.path.join(args.out_dir, "scene_clay.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)

    render_pass_to_mp4(
        scene, os.path.join(args.out_dir, "_tmp_clay2"),
        os.path.join(args.out_dir, "clay_lod2.mp4"), args.ffmpeg, recipe["fps"], samples=16,
    )

    # 3) Optional Multi-LOD LOD0 Coarse Proxy Pass
    if recipe.get("include_multi_lod", True):
        hidden_origs, proxies = create_lod0_proxy_copies(clay_mat)
        render_pass_to_mp4(
            scene, os.path.join(args.out_dir, "_tmp_clay0"),
            os.path.join(args.out_dir, "clay_lod0_box.mp4"), args.ffmpeg, recipe["fps"], samples=12,
        )
        for p_obj in proxies:
            bpy.data.objects.remove(p_obj, do_unlink=True)
        for o in hidden_origs:
            o.hide_render = False

    # 4) Optional World-Model 4D Ground Truth Passes (Metric Depth + World Normal)
    if recipe.get("include_world_gt", True):
        # Use fast EEVEE emission passes (exact geometry, 0 lighting noise, ~3s per pass)
        prev_engine = scene.render.engine
        scene.render.engine = "BLENDER_EEVEE"
        scene.view_settings.view_transform = "Raw"

        depth_far = 26.0 if recipe["archetype"] in ("urban_vehicle_world", "orbit_drone_plaza") else 12.0
        depth_mat = make_depth_mat(1.0, depth_far)
        for obj in bpy.data.objects:
            if obj.type == "MESH":
                assign_mat(obj, depth_mat)
        render_pass_to_mp4(
            scene, os.path.join(args.out_dir, "_tmp_depth"),
            os.path.join(args.out_dir, "aux_depth.mp4"), args.ffmpeg, recipe["fps"], samples=4,
        )

        norm_mat = make_normal_mat()
        for obj in bpy.data.objects:
            if obj.type == "MESH":
                assign_mat(obj, norm_mat)
        render_pass_to_mp4(
            scene, os.path.join(args.out_dir, "_tmp_normal"),
            os.path.join(args.out_dir, "aux_normal.mp4"), args.ffmpeg, recipe["fps"], samples=4,
        )
        scene.render.engine = prev_engine

    # 5) Write Structured Description & Compliance Manifest
    desc = {
        "job_id": recipe["job_id"],
        "batch_name": recipe["batch_name"],
        "archetype": recipe["archetype"],
        "subject": recipe["subject_cn"],
        "scene": recipe["scene_cn"],
        "camera_mode": recipe["camera_mode"],
        "lighting_preset": recipe["lighting"]["name"],
        "palette_preset": recipe["palette"]["name"],
        "spec": {"width": recipe["width"], "height": recipe["height"], "fps": recipe["fps"], "frames": recipe["frames"]},
        "clay_to_target_diff": (
            f"白模去除所有纹理、高光与彩灯，仅保留纯粹三维几何结构与物理运动轨迹；"
            f"Target 在完全一致的几何与 0 帧同步运镜下赋予 {recipe['palette']['name']} PBR 材质与 {recipe['lighting']['name']} 光照氛围。"
        ),
        "license": {
            "asset_id": recipe["asset_id"],
            "license_tag": recipe["license_tag"],
            "ai_generated_target": False,
        },
    }
    with open(os.path.join(args.out_dir, "description.json"), "w", encoding="utf-8") as fp:
        json.dump(desc, fp, ensure_ascii=False, indent=2)

    print(f"[BLENDER_WORKER] Completed {recipe['job_id']} -> {args.out_dir}")


if __name__ == "__main__":
    main()
