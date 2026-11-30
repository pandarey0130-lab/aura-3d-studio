"""AI-Authored Blender 5.2+ Scene Execution Sandbox & Multi-Channel 4D Renderer.

Executes custom Python 3D scene code authored dynamically by the Scene-Coder AI Agent,
providing a rich, crash-proof SceneSDK + automatic anti-clipping camera guard +
single-pass output of:
  - target.mp4, clay_lod2.mp4, clay_lod0_box.mp4
  - aux_depth.mp4, aux_normal.mp4
  - camera_trajectory.json (OpenGL + OpenCV), object_trajectories.json
  - scene_clay.blend (zero external dependencies)
  - vlm_contact_sheet.jpg (for Multimodal VLM Critic Agent visual inspection!)
"""
import argparse
import importlib.util
import json
import math
import os
import subprocess
import sys

import bpy
from mathutils import Matrix, Vector


class SceneSDK:
    """High-level Blender 5.2+ SDK passed to AI-generated scene scripts."""

    def __init__(self, recipe: dict):
        self.recipe = recipe
        self.frames = int(recipe["frames"])
        self.fps = int(recipe["fps"])
        self.tracked = []
        self.cam_target = Vector((0.0, 0.0, 1.4))
        self._cam_aim_fn = None
        self._hdri_loaded = False
        self.assets_dir = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"))

    def _resolve_asset_path(self, ref: str) -> str:
        """Resolve ASCII asset_id, relative path under assets/, or absolute path (auto-healing CJK typos)."""
        if not ref:
            return ""
        if os.path.isfile(ref):
            return ref
        # Try relative to assets_dir
        rel_try = os.path.join(self.assets_dir, ref.lstrip("/"))
        if os.path.isfile(rel_try):
            return rel_try
        # Lookup by asset_id or basename inside asset_registry.json
        reg_path = os.path.join(self.assets_dir, "asset_registry.json")
        base_target = os.path.basename(ref).lower()
        if os.path.isfile(reg_path):
            try:
                with open(reg_path, "r", encoding="utf-8") as f:
                    for a in json.load(f):
                        fp = a.get("file_path") or ""
                        if not os.path.isfile(fp):
                            continue
                        if a.get("asset_id") == ref or os.path.basename(fp).lower() == base_target:
                            return fp
            except Exception:
                pass
        # Walk assets_dir by basename as final fallback
        if base_target and os.path.isdir(self.assets_dir):
            for root, _, files in os.walk(self.assets_dir):
                for fn in files:
                    if fn.lower() == base_target:
                        return os.path.join(root, fn)
        return ref

    def mat(self, name, rgb, metallic=0.15, roughness=0.4, emission_rgb=None, emission=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        # Prevent pitch-black EEVEE surfaces by enforcing realistic physical albedo floor
        r, g, b = max(0.08, float(rgb[0])), max(0.08, float(rgb[1])), max(0.09, float(rgb[2]))
        bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
        bsdf.inputs["Metallic"].default_value = min(0.82, float(metallic))
        bsdf.inputs["Roughness"].default_value = max(0.12, float(roughness))
        if emission_rgb and emission > 0 and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (float(emission_rgb[0]), float(emission_rgb[1]), float(emission_rgb[2]), 1.0)
            bsdf.inputs["Emission Strength"].default_value = min(25.0, float(emission))
        return m

    def _assign(self, obj, mat):
        if obj.type == "MESH" and mat is not None:
            if len(obj.data.materials) == 0:
                obj.data.materials.append(mat)
            else:
                obj.data.materials[0] = mat

    def box(self, name, loc, size, mat, rot=(0, 0, 0), bevel=0.03, parent=None):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
        o = bpy.context.active_object
        o.name = name
        o.scale = size
        bpy.ops.object.transform_apply(scale=True)
        if bevel and bevel > 0:
            mod = o.modifiers.new("Bevel", "BEVEL")
            mod.width = float(bevel)
            mod.segments = 2
        self._assign(o, mat)
        if parent:
            o.parent = parent
        return o

    def cylinder(self, name, loc, radius, depth, mat, rot=(0, 0, 0), verts=28, parent=None):
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
        o = bpy.context.active_object
        o.name = name
        self._assign(o, mat)
        if parent:
            o.parent = parent
        return o

    def sphere(self, name, loc, radius, mat, segs=28, parent=None):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=18, radius=radius, location=loc)
        o = bpy.context.active_object
        o.name = name
        self._assign(o, mat)
        if parent:
            o.parent = parent
        return o

    def torus(self, name, loc, major_r, minor_r, mat, rot=(0, 0, 0), parent=None):
        bpy.ops.mesh.primitive_torus_add(major_radius=major_r, minor_radius=minor_r, location=loc, rotation=rot)
        o = bpy.context.active_object
        o.name = name
        self._assign(o, mat)
        if parent:
            o.parent = parent
        return o

    def cone(self, name, loc, r1, r2, depth, mat, rot=(0, 0, 0), verts=24, parent=None):
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
        o = bpy.context.active_object
        o.name = name
        self._assign(o, mat)
        if parent:
            o.parent = parent
        return o

    def empty(self, name, loc=(0, 0, 0), parent=None):
        o = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(o)
        o.location = loc
        if parent:
            o.parent = parent
        return o

    def point_light(self, name, loc, rgb=(1.0, 0.9, 0.7), energy=200.0, parent=None):
        ld = bpy.data.lights.new(name, type="POINT")
        ld.color = rgb
        ld.energy = float(energy)
        o = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(o)
        o.location = loc
        if parent:
            o.parent = parent
        return o

    def track(self, obj):
        self.tracked.append(obj)

    def load_asset(self, file_path, name="Imported_Asset", loc=(0, 0, 0), target_height=2.0, rot=(0, 0, 0)):
        """Load a REAL external .glb/.gltf/.fbx/.obj/.blend 3D asset (by asset_id, relative path, or full path)."""
        file_path = self._resolve_asset_path(str(file_path))
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"Asset file not found: {file_path}")
        before = set(bpy.data.objects)
        ext = os.path.splitext(file_path)[1].lower()
        if ext in (".glb", ".gltf"):
            bpy.ops.import_scene.gltf(filepath=file_path)
        elif ext == ".fbx":
            bpy.ops.import_scene.fbx(filepath=file_path)
        elif ext == ".obj":
            bpy.ops.wm.obj_import(filepath=file_path)
        elif ext == ".blend":
            with bpy.data.libraries.load(file_path, link=False) as (data_from, data_to):
                data_to.objects = [o for o in data_from.objects]
            for obj in data_to.objects:
                if obj is not None:
                    bpy.context.collection.objects.link(obj)
        else:
            raise ValueError(f"Unsupported 3D asset format: {ext}")

        imported = [o for o in bpy.data.objects if o not in before]
        root = self.empty(name, loc=(0, 0, 0))
        meshes = [o for o in imported if o.type == "MESH"]
        for o in imported:
            if o.parent is None:
                o.parent = root
        # Compute combined world bbox and normalize height + ground snap
        bpy.context.view_layer.update()
        if meshes:
            zs, xs, ys = [], [], []
            for m in meshes:
                for corner in m.bound_box:
                    wc = m.matrix_world @ Vector(corner)
                    xs.append(wc.x); ys.append(wc.y); zs.append(wc.z)
            h = max(0.01, max(zs) - min(zs))
            scale_f = float(target_height) / h
            root.scale = (scale_f, scale_f, scale_f)
            bpy.context.view_layer.update()
            ws = [m.matrix_world @ Vector(c) for m in meshes for c in m.bound_box]
            min_z = min(v.z for v in ws)
            cx = (min(v.x for v in ws) + max(v.x for v in ws)) * 0.5
            cy = (min(v.y for v in ws) + max(v.y for v in ws)) * 0.5
            root.location = (loc[0] - cx, loc[1] - cy, loc[2] - min_z)
        else:
            root.location = loc
        root.rotation_euler = rot
        return root

    def load_hdri(self, hdri_path, strength=1.0):
        """Load a REAL .hdr/.exr environment map (by asset_id, relative path, or full path) into World Shader."""
        hdri_path = self._resolve_asset_path(str(hdri_path))
        if not hdri_path or not os.path.isfile(hdri_path):
            return False
        world = bpy.context.scene.world
        if not world:
            world = bpy.data.worlds.new("World")
            bpy.context.scene.world = world
        world.use_nodes = True
        nt = world.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputWorld")
        bg = nt.nodes.new("ShaderNodeBackground")
        bg.inputs["Strength"].default_value = max(0.55, float(strength))
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdri_path, check_existing=True)
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
        self._hdri_loaded = True
        return True

    def _is_hero_or_ground(self, obj) -> bool:
        if obj is None:
            return True
        nm = obj.name.lower()
        if any(k in nm for k in ("ground", "floor", "road", "plaza", "table", "drone", "hero", "car", "sedan", "arm", "plasma", "flame", "wing", "thruster", "cockpit")):
            return True
        cur = obj
        while cur is not None:
            if cur in self.tracked:
                return True
            cur = cur.parent
        return False

    def set_camera_keyframes(self, pos_fn, aim_fn, lens_fn=None):
        """Animate main camera with frame-accurate ray-cast obstacle clearance guard."""
        cam_data = bpy.data.cameras.new("MainCamera")
        cam_obj = bpy.data.objects.new("MainCamera", cam_data)
        bpy.context.collection.objects.link(cam_obj)
        bpy.context.scene.camera = cam_obj
        self._cam_aim_fn = aim_fn

        scene = bpy.context.scene
        for f in range(1, self.frames + 1):
            scene.frame_set(f)
            t = (f - 1) / max(1, self.frames - 1)
            pos = Vector(pos_fn(t))
            aim = Vector(aim_fn(t))
            lens = float(lens_fn(t)) if lens_fn else 32.0
            if pos.z < 0.75:
                pos.z = 0.75

            # Frame-accurate ray-cast obstacle clearance check (from aim -> pos)
            depsgraph = bpy.context.evaluated_depsgraph_get()
            vec = pos - aim
            dist = vec.length
            if dist > 1.2:
                direction = vec.normalized()
                # Start ray slightly outside aim (1.2m) so we don't hit the hero itself
                origin = aim + direction * min(1.2, dist * 0.25)
                cast_dist = max(0.2, dist - min(1.2, dist * 0.25))
                hit, hit_loc, _, _, hit_obj, _ = scene.ray_cast(depsgraph, origin, direction, distance=cast_dist)
                if hit and not self._is_hero_or_ground(hit_obj):
                    clear_d = max(2.2, (hit_loc - aim).length - 0.85)
                    pos = aim + direction * clear_d
                    if pos.z < 0.85:
                        pos.z = 0.85

            rot = (aim - pos).to_track_quat("-Z", "Y").to_euler()
            cam_obj.location = pos
            cam_obj.rotation_euler = rot
            cam_data.lens = max(18.0, min(95.0, lens))
            cam_obj.keyframe_insert("location", frame=f)
            cam_obj.keyframe_insert("rotation_euler", frame=f)
            cam_data.keyframe_insert("lens", frame=f)
        return cam_obj


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--recipe", required=True)
    p.add_argument("--scene-code", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--ffmpeg", default="/opt/homebrew/bin/ffmpeg")
    return p.parse_args(argv)


def make_clay_mat():
    m = bpy.data.materials.new("MAT_CLAY_STUDIO")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.83, 0.83, 0.85, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.65
    return m


def make_depth_mat(near_m=1.0, far_m=28.0):
    m = bpy.data.materials.new("MAT_WORLD_DEPTH")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    cam = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = near_m
    mr.inputs["From Max"].default_value = far_m
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    nt.links.new(cam.outputs["View Z Depth"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return m


def make_normal_mat():
    m = bpy.data.materials.new("MAT_WORLD_NORMAL")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    vm1 = nt.nodes.new("ShaderNodeVectorMath")
    vm1.operation = "SCALE"
    vm1.inputs["Scale"].default_value = 0.5
    vm2 = nt.nodes.new("ShaderNodeVectorMath")
    vm2.operation = "ADD"
    vm2.inputs[1].default_value = (0.5, 0.5, 0.5)
    nt.links.new(geom.outputs["Normal"], vm1.inputs[0])
    nt.links.new(vm1.outputs["Vector"], vm2.inputs[0])
    nt.links.new(vm2.outputs["Vector"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return m


def override_all_mesh_mats(mat):
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            if len(obj.data.materials) == 0:
                obj.data.materials.append(mat)
            else:
                for i in range(len(obj.data.materials)):
                    obj.data.materials[i] = mat


def setup_base_lighting(lighting: dict, is_clay: bool = False):
    scene = bpy.context.scene
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if is_clay:
        bg.inputs["Color"].default_value = (0.34, 0.35, 0.38, 1.0)
        bg.inputs["Strength"].default_value = 0.95
        for o in list(bpy.data.objects):
            if o.type == "LIGHT":
                bpy.data.objects.remove(o, do_unlink=True)
    else:
        raw_bg = lighting.get("bg_rgb", [0.10, 0.13, 0.19])
        bg_rgb = [max(0.06, float(c)) for c in raw_bg]
        bg.inputs["Color"].default_value = (*bg_rgb, 1.0)
        bg.inputs["Strength"].default_value = max(0.85, float(lighting.get("bg_strength", 0.95)))

    sun_data = bpy.data.lights.new("SunKey", type="SUN")
    sun_data.energy = 3.8 if is_clay else max(4.2, float(lighting.get("sun_energy", 5.5)))
    sun_data.color = (1.0, 1.0, 1.0) if is_clay else tuple(lighting.get("sun_rgb", [1.0, 0.82, 0.58]))
    sun = bpy.data.objects.new("SunKey", sun_data)
    bpy.context.collection.objects.link(sun)
    # Clamp sun elevation strictly above horizon [16°, 75°] so twilight scenes never shine from underground!
    sun_elev_deg = max(16.0, min(75.0, float(lighting.get("sun_elev_deg", 30))))
    elev = math.radians(42.0) if is_clay else math.radians(90.0 - sun_elev_deg)
    sun.rotation_euler = (elev, 0.0, math.radians(40))

    fill_d = bpy.data.lights.new("FillArea", type="AREA")
    fill_d.energy = 170.0 if is_clay else 260.0
    fill_d.size = 14.0
    fill_d.color = (1.0, 1.0, 1.0) if is_clay else (0.82, 0.90, 1.0)
    fill = bpy.data.objects.new("FillArea", fill_d)
    bpy.context.collection.objects.link(fill)
    fill.location = (-9.0, -9.0, 11.0)
    fill.rotation_euler = (math.radians(45), 0.0, math.radians(-45))

    if not is_clay:
        rim_d = bpy.data.lights.new("RimArea", type="AREA")
        rim_d.energy = 220.0
        rim_d.size = 12.0
        rim_d.color = (0.78, 0.88, 1.0)
        rim = bpy.data.objects.new("RimArea", rim_d)
        bpy.context.collection.objects.link(rim)
        rim.location = (10.0, 10.0, 9.5)
        rim.rotation_euler = (math.radians(50), 0.0, math.radians(135))


def render_pass(scene, tmp_dir, out_mp4, ffmpeg_bin, fps, samples=20):
    os.makedirs(tmp_dir, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(tmp_dir, "frame_")
    if scene.render.engine == "BLENDER_EEVEE" and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = samples
    elif scene.render.engine == "CYCLES":
        scene.cycles.samples = samples
    bpy.ops.render.render(animation=True)
    subprocess.check_call([
        ffmpeg_bin, "-y", "-v", "error", "-framerate", str(fps),
        "-i", os.path.join(tmp_dir, "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
        "-r", str(fps), out_mp4,
    ])
    for fn in os.listdir(tmp_dir):
        if fn.endswith(".png"):
            os.remove(os.path.join(tmp_dir, fn))
    os.rmdir(tmp_dir)


def create_lod0_proxies(clay_mat):
    hidden, proxies = [], []
    for obj in list(bpy.data.objects):
        if obj.type != "MESH" or any(k in obj.name.lower() for k in ("ground", "floor", "road", "table", "wall")):
            continue
        bbox = [Vector(c) for c in obj.bound_box]
        mins = Vector((min(v.x for v in bbox), min(v.y for v in bbox), min(v.z for v in bbox)))
        maxs = Vector((max(v.x for v in bbox), max(v.y for v in bbox), max(v.z for v in bbox)))
        dims = maxs - mins
        if dims.length < 0.06:
            continue
        center = (mins + maxs) * 0.5
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        pr = bpy.context.active_object
        pr.name = f"LOD0_{obj.name}"
        pr.scale = (max(0.05, dims.x), max(0.05, dims.y), max(0.05, dims.z))
        bpy.ops.object.transform_apply(scale=True)
        for v in pr.data.vertices:
            v.co += center
        pr.parent = obj
        pr.matrix_parent_inverse = Matrix.Identity(4)
        pr.data.materials.append(clay_mat)
        obj.hide_render = True
        hidden.append(obj)
        proxies.append(pr)
    return hidden, proxies


def export_4d_gt(cam_obj, tracked, recipe, out_dir):
    scene = bpy.context.scene
    w, h, n = recipe["width"], recipe["height"], recipe["frames"]
    sw = cam_obj.data.sensor_width
    cv_flip = Matrix(((1, 0, 0, 0), (0, -1, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))
    cam_frames, obj_frames = [], []
    for f in range(1, n + 1):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ce = cam_obj.evaluated_get(dg)
        fl = ce.data.lens
        fx = fl / sw * w
        c2w_gl = ce.matrix_world.copy()
        w2c_gl = c2w_gl.inverted()
        c2w_cv = c2w_gl @ cv_flip
        cam_frames.append({
            "frame": f, "time_sec": round((f - 1) / recipe["fps"], 4), "focal_mm": round(fl, 3),
            "K": [[round(fx, 3), 0.0, round(w * 0.5, 3)], [0.0, round(fx, 3), round(h * 0.5, 3)], [0.0, 0.0, 1.0]],
            "cam_to_world_opengl": [[round(v, 5) for v in row] for row in c2w_gl],
            "cam_to_world_opencv": [[round(v, 5) for v in row] for row in c2w_cv],
            "world_to_cam_opengl": [[round(v, 5) for v in row] for row in w2c_gl],
        })
        fobjs = {}
        for o in tracked:
            if o.name in bpy.data.objects:
                oe = o.evaluated_get(dg)
                loc = oe.matrix_world.translation
                rot = oe.matrix_world.to_euler()
                fobjs[o.name] = {
                    "location_xyz": [round(loc.x, 4), round(loc.y, 4), round(loc.z, 4)],
                    "rotation_euler_rad": [round(rot.x, 4), round(rot.y, 4), round(rot.z, 4)],
                }
        obj_frames.append({"frame": f, "objects": fobjs})

    with open(os.path.join(out_dir, "camera_trajectory.json"), "w", encoding="utf-8") as fp:
        json.dump({"job_id": recipe["job_id"], "fps": recipe["fps"], "width": w, "height": h, "frames": cam_frames}, fp, indent=2)
    with open(os.path.join(out_dir, "object_trajectories.json"), "w", encoding="utf-8") as fp:
        json.dump({"job_id": recipe["job_id"], "fps": recipe["fps"], "frames": obj_frames}, fp, indent=2)


def enable_cycles_gpu(scene):
    """Auto-enable NVIDIA OPTIX / CUDA or Apple METAL GPU for headless Cycles raytracing (Colab T4/L4/A100 ready)."""
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    if hasattr(scene.cycles, "use_adaptive_sampling"):
        scene.cycles.use_adaptive_sampling = True
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("OPTIX", "CUDA", "METAL"):
            try:
                prefs.compute_device_type = backend
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type != "CPU"]
                if gpus:
                    for d in prefs.devices:
                        d.use = (d.type != "CPU")
                    print(f"[CYCLES_GPU] Active backend={backend} | devices={[d.name for d in gpus]}")
                    return backend
            except Exception:
                continue
    except Exception as exc:
        print(f"[CYCLES_GPU] Fallback to CPU ({exc})")
    scene.cycles.device = "CPU"
    return "CPU"


def main():
    args = parse_args()
    with open(args.recipe, "r", encoding="utf-8") as f:
        recipe = json.load(f)
    os.makedirs(args.out_dir, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = recipe.get("engine", os.environ.get("AURA_DEFAULT_ENGINE", "BLENDER_EEVEE"))
    scene.render.resolution_x = int(recipe["width"])
    scene.render.resolution_y = int(recipe["height"])
    scene.render.resolution_percentage = 100
    scene.render.fps = int(recipe["fps"])
    scene.frame_start = 1
    scene.frame_end = int(recipe["frames"])
    if scene.render.engine == "CYCLES":
        enable_cycles_gpu(scene)

    setup_base_lighting(recipe.get("lighting", {}), is_clay=False)

    # Dynamically load and execute the AI-authored Blender scene module
    spec = importlib.util.spec_from_file_location("ai_scene_code", args.scene_code)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sdk = SceneSDK(recipe)
    mod.build_scene(sdk)

    if scene.camera is None:
        sdk.set_camera_keyframes(
            lambda t: (8.0 * math.sin(-0.6 + 1.4 * t), -8.0 * math.cos(-0.6 + 1.4 * t), 3.0),
            lambda t: (0.0, 0.0, 1.5),
        )

    # Auto-load preferred HDRI from recipe if scene script didn't already load one
    pref_hdri = recipe.get("preferred_hdri_path")
    if pref_hdri and not sdk._hdri_loaded and os.path.isfile(pref_hdri):
        sdk.load_hdri(pref_hdri, strength=1.05)

    # Fast Pre-Flight Camera Occlusion Check (fails in <1s instead of wasting 150s rendering a blank wall!)
    check_frames = [1, max(1, recipe["frames"] // 2), recipe["frames"]]
    for cf in check_frames:
        scene.frame_set(cf)
        dg = bpy.context.evaluated_depsgraph_get()
        ce = scene.camera.evaluated_get(dg)
        cam_loc = ce.matrix_world.translation
        fwd = (ce.matrix_world.to_3x3() @ Vector((0.0, 0.0, -1.0))).normalized()
        right = (ce.matrix_world.to_3x3() @ Vector((1.0, 0.0, 0.0))).normalized()
        up = (ce.matrix_world.to_3x3() @ Vector((0.0, 1.0, 0.0))).normalized()
        blocked_hits = 0
        blockers = set()
        for dx, dy in ((0.0, 0.0), (0.14, 0.0), (-0.14, 0.0), (0.0, 0.10), (0.0, -0.10)):
            rdir = (fwd + right * dx + up * dy).normalized()
            hit, hloc, _, _, hobj, _ = scene.ray_cast(dg, cam_loc, rdir, distance=1.35)
            if hit and hobj and not sdk._is_hero_or_ground(hobj):
                blocked_hits += 1
                blockers.add(hobj.name)
        if blocked_hits >= 4:
            raise RuntimeError(
                f"[PREFLIGHT_CAMERA_BLOCKED] Frame {cf} camera at ({cam_loc.x:.2f},{cam_loc.y:.2f},{cam_loc.z:.2f}) "
                f"is blocked (<1.35m) by {sorted(blockers)}. Move buildings outside camera orbit radius or keep camera inside clear corridor!"
            )

    export_4d_gt(scene.camera, sdk.tracked, recipe, args.out_dir)

    # 1. Target pass (48 samples for Cycles OptiX/CUDA photoreal + OIDN denoise; 24 for EEVEE)
    tgt_samples = 48 if scene.render.engine == "CYCLES" else 24
    render_pass(scene, os.path.join(args.out_dir, "_tmp_target"), os.path.join(args.out_dir, "target.mp4"), args.ffmpeg, recipe["fps"], samples=tgt_samples)

    # 2. Clay LOD2 pass + save clean .blend
    clay_mat = make_clay_mat()
    setup_base_lighting(recipe.get("lighting", {}), is_clay=True)
    override_all_mesh_mats(clay_mat)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out_dir, "scene_clay.blend"), compress=True)
    render_pass(scene, os.path.join(args.out_dir, "_tmp_clay2"), os.path.join(args.out_dir, "clay_lod2.mp4"), args.ffmpeg, recipe["fps"], samples=16)

    # 3. Optional Multi-LOD LOD0 pass
    if recipe.get("include_multi_lod", True):
        hidden, proxies = create_lod0_proxies(clay_mat)
        render_pass(scene, os.path.join(args.out_dir, "_tmp_clay0"), os.path.join(args.out_dir, "clay_lod0_box.mp4"), args.ffmpeg, recipe["fps"], samples=12)
        for pr in proxies:
            bpy.data.objects.remove(pr, do_unlink=True)
        for o in hidden:
            o.hide_render = False

    # 4. Optional World-Model 4D Depth + Normal passes (headless Colab safe: stay on 1-sample Cycles when engine=CYCLES!)
    if recipe.get("include_world_gt", True):
        prev_eng = scene.render.engine
        scene.view_settings.view_transform = "Raw"
        if prev_eng == "CYCLES":
            prev_bounces = scene.cycles.max_bounces
            prev_denoise = scene.cycles.use_denoising
            scene.cycles.max_bounces = 0
            scene.cycles.use_denoising = False
            gt_samples = 1
        else:
            scene.render.engine = "BLENDER_EEVEE"
            gt_samples = 4
        override_all_mesh_mats(make_depth_mat(1.0, 26.0))
        render_pass(scene, os.path.join(args.out_dir, "_tmp_depth"), os.path.join(args.out_dir, "aux_depth.mp4"), args.ffmpeg, recipe["fps"], samples=gt_samples)
        override_all_mesh_mats(make_normal_mat())
        render_pass(scene, os.path.join(args.out_dir, "_tmp_normal"), os.path.join(args.out_dir, "aux_normal.mp4"), args.ffmpeg, recipe["fps"], samples=gt_samples)
        if prev_eng == "CYCLES":
            scene.cycles.max_bounces = prev_bounces
            scene.cycles.use_denoising = prev_denoise
        scene.render.engine = prev_eng

    print(f"[AI_BLENDER_RUNNER] Done -> {args.out_dir}")


if __name__ == "__main__":
    main()
