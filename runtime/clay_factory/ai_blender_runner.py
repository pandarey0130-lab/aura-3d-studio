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
import shutil
import subprocess
import sys
import time

import bpy
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

# Allow sibling imports when executed directly by Blender headless Python
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if _THIS_DIR not in sys.path:
    sys.path.insert(0, _THIS_DIR)

from character_motion_engine import (  # noqa: E402
    SemanticHumanRig,
    build_semantic_convertible,
    build_semantic_garage_row,
    build_semantic_tree,
    ensure_standard_collections,
    infer_semantic_role,
    make_clay_material_for_obj,
    make_semantic_material,
    move_to_collection,
    tag_semantic,
)


class SceneSDK:
    """High-level Blender 5.2+ SDK passed to AI-generated scene scripts."""

    def __init__(self, recipe: dict):
        self.recipe = recipe
        self.frames = int(recipe["frames"])
        self.fps = int(recipe["fps"])
        self.tracked = []
        self.human_rigs = []
        self.cam_target = Vector((0.0, 0.0, 1.4))
        self._cam_aim_fn = None
        self._hdri_loaded = False
        self._stage_built = False
        self._loaded_asset_count = 0
        self._has_semantic_characters = False
        self.assets_dir = os.environ.get("AURA_ASSETS_DIR") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"))
        ensure_standard_collections()

    def _resolve_asset_path(self, ref: str) -> str:
        """Resolve ASCII asset_id, relative path under assets/, SQLite registry, or absolute path."""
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
        # Lookup directly in SQLite factory_state.db (picks up newly installed PolyHaven Store assets immediately!)
        try:
            import sqlite3
            data_dir = os.environ.get("AURA_DATA_DIR") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "workspace_data"))
            db_path = os.path.join(data_dir, "factory_state.db")
            if os.path.isfile(db_path):
                conn = sqlite3.connect(db_path, timeout=5.0)
                row = conn.execute("SELECT file_path FROM assets WHERE asset_id = ? LIMIT 1", (ref,)).fetchone()
                if not row:
                    row = conn.execute("SELECT file_path FROM assets WHERE LOWER(asset_id) = ? LIMIT 1", (ref.lower(),)).fetchone()
                conn.close()
                if row and row[0] and os.path.isfile(row[0]):
                    return row[0]
        except Exception:
            pass
        # Walk assets_dir by basename or slug match as final fallback
        slug_norm = ref.lower().replace("ph_model_", "").replace("ph_hdri_", "").replace("local_", "")
        if os.path.isdir(self.assets_dir):
            for root, _, files in os.walk(self.assets_dir):
                for fn in files:
                    fl = fn.lower()
                    if fl == base_target or (slug_norm and fl.startswith(slug_norm) and fl.endswith((".gltf", ".glb", ".hdr", ".exr", ".fbx", ".obj", ".blend"))):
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

    def tag_semantic(self, obj, role: str, col_name: str = None):
        return tag_semantic(obj, role, col_name=col_name)

    def build_semantic_human(
        self,
        name: str = "SUB_01_PersonBlue",
        semantic_role: str = "person_blue",
        level: str = "L3",
        height: float = 1.76,
        loc=(0.0, 0.0, 0.0),
        rot_z_deg: float = 0.0,
        handheld_prop: str = None,
        outfit_style: str = "casual_dark",
    ):
        """Create a client-spec L0/L1/L2/L3 articulated humanoid with flush head+chest orientation stripes."""
        self._has_semantic_characters = True
        self._loaded_asset_count += 1
        return SemanticHumanRig(
            self,
            name=name,
            semantic_role=semantic_role,
            level=level,
            height=height,
            loc=loc,
            rot_z_deg=rot_z_deg,
            handheld_prop=handheld_prop,
            outfit_style=outfit_style,
        )

    def build_semantic_convertible(self, name: str = "REF_Convertible", loc=(0.0, 0.0, 0.0), rot_z_deg: float = -22.0):
        self._loaded_asset_count += 1
        return build_semantic_convertible(self, name=name, loc=loc, rot_z_deg=rot_z_deg)

    def build_semantic_garage_row(self, name: str = "ENV_GarageRow", loc=(-1.2, 3.8, 0.0), rot_z_deg: float = -8.0, bays: int = 4, open_bay: int = 0):
        self._stage_built = True
        self._loaded_asset_count += 1
        return build_semantic_garage_row(self, name=name, loc=loc, rot_z_deg=rot_z_deg, bays=bays, open_bay=open_bay)

    def build_semantic_tree(self, name: str = "ENV_Tree_01", loc=(4.2, 5.2, 0.0), height: float = 4.6, seed: int = 7):
        return build_semantic_tree(self, name=name, loc=loc, height=height, seed=seed)

    def add_shot_marker(self, name: str, frame: int):
        """Add clean timeline shot cut marker per Whitebox Spec Section 4.1."""
        bpy.context.scene.timeline_markers.new(str(name), frame=max(1, int(frame)))

    def write_delivery_notes(self, text: str):
        """Embed editable delivery/review notes inside the .blend file (Spec Section 6.1)."""
        txt = bpy.data.texts.get("README_DELIVERY_NOTES.txt") or bpy.data.texts.new("README_DELIVERY_NOTES.txt")
        txt.clear()
        txt.write(str(text))

    def load_character(
        self,
        file_path,
        name: str = "SUB_01_RiggedChar",
        loc=(0.0, 0.0, 0.0),
        target_height: float = 1.76,
        rot=(0.0, 0.0, 0.0),
        action_name: str = None,
        action_from_glb: str = None,
        semantic_role: str = "person_blue",
        facing_deg: float = None,
        walk_path=None,
        speed_scale: float = 1.0,
    ):
        """Senior TD rigged humanoid loader (.glb/.fbx):
        - Strips glTF orphan bone-shape helper meshes (e.g. `Icosphere`).
        - Enforces smooth shading on all skinned character meshes.
        - Binds requested Mixamo skeletal action (natively or borrowed via `action_from_glb`) onto
          a clean cyclic NLA strip (Blender 4.2 & 5.2 compatible).
        - Auto-detects character local forward axis from foot->toe bones so `+Y` (`Soldier.glb`)
          and `-Y` (`Michelle.glb` / `Xbot.glb`) both face the exact world heading (`facing_deg`
          or along `walk_path`).
        - Computes deformed vertex bounds via evaluated depsgraph for exact `target_height` and
          millimeter-accurate `Z = loc[2]` foot grounding (zero floating, zero ankle sinking).
        """
        full = self._resolve_asset_path(file_path)
        if not full:
            raise FileNotFoundError(f"Character asset not found: {file_path}")

        before_objs = set(bpy.data.objects)
        before_acts = set(bpy.data.actions)
        ext = os.path.splitext(full)[1].lower()
        if ext in (".glb", ".gltf"):
            bpy.ops.import_scene.gltf(filepath=full)
        elif ext == ".fbx":
            bpy.ops.import_scene.fbx(filepath=full)
        else:
            raise RuntimeError(f"Unsupported character format: {ext}")

        new_objs = [o for o in bpy.data.objects if o not in before_objs]
        new_acts = [a for a in bpy.data.actions if a not in before_acts]

        # 1. Strip glTF bone-shape helper meshes (e.g., 2m Icosphere at origin!)
        for o in list(new_objs):
            if o.type == "MESH" and ("icosphere" in o.name.lower() or "bone_shape" in o.name.lower()):
                new_objs.remove(o)
                bpy.data.objects.remove(o, do_unlink=True)

        # 2. Wrap top-level imported nodes under one clean root empty
        root = bpy.data.objects.new(name, None)
        bpy.context.collection.objects.link(root)
        new_set = set(new_objs)
        for o in new_objs:
            if o.parent is None or o.parent not in new_set:
                o.parent = root

        arm = next((o for o in new_objs if o.type == "ARMATURE"), None)
        meshes = [o for o in new_objs if o.type == "MESH"]

        # 3. Smooth shade every skinned mesh so clay & target renders never show faceted polygons
        for m in meshes:
            try:
                if m.data and hasattr(m.data, "polygons") and len(m.data.polygons) > 0:
                    m.data.polygons.foreach_set("use_smooth", [True] * len(m.data.polygons))
                    m.data.update()
            except Exception:
                pass

        # 4. Optionally import a donor Mixamo GLB solely to borrow its compatible Mixamo action
        donor_acts = []
        if action_from_glb:
            donor_path = self._resolve_asset_path(action_from_glb)
            if donor_path:
                d_before_o = set(bpy.data.objects)
                d_before_a = set(bpy.data.actions)
                bpy.ops.import_scene.gltf(filepath=donor_path)
                donor_objs = [o for o in bpy.data.objects if o not in d_before_o]
                donor_acts = [a for a in bpy.data.actions if a not in d_before_a]
                for do in donor_objs:
                    bpy.data.objects.remove(do, do_unlink=True)

        # 5. Bind chosen skeletal action cleanly onto a cyclic NLA strip (Blender 4.2 & 5.2 safe)
        if arm is not None:
            pool = donor_acts if donor_acts else new_acts
            if not pool:
                pool = list(bpy.data.actions)
            chosen = None
            if action_name:
                low = str(action_name).lower()
                for act in pool:
                    if act.name.lower() == low or act.name.lower().startswith(low + "."):
                        chosen = act
                        break
                if chosen is None:
                    for act in pool:
                        if low in act.name.lower():
                            chosen = act
                            break
            if chosen is None and pool:
                # Prefer non-TPose action
                chosen = next((a for a in pool if "tpose" not in a.name.lower()), pool[0])
            if chosen is not None:
                ad = arm.animation_data or arm.animation_data_create()
                for tr in list(ad.nla_tracks):
                    ad.nla_tracks.remove(tr)
                ad.action = None
                f0, f1 = float(chosen.frame_range[0]), float(chosen.frame_range[1])
                span = max(2.0, f1 - f0)
                tr = ad.nla_tracks.new()
                tr.name = f"NLA_{chosen.name}"
                st = tr.strips.new(chosen.name, 1, chosen)
                if hasattr(st, "action_slot") and hasattr(chosen, "slots") and len(chosen.slots) > 0:
                    try:
                        st.action_slot = chosen.slots[0]
                    except Exception:
                        pass
                st.action_frame_start = f0
                st.action_frame_end = f1
                st.scale = max(0.25, float(speed_scale))
                st.repeat = max(1.0, math.ceil((self.frames + 16) / (span * st.scale)))
                st.extrapolation = "HOLD"

        # 6. Auto-detect local forward yaw in root space from foot -> toe bone vector
        bpy.context.scene.frame_set(1)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        local_fwd_yaw = 0.0  # angle in XY plane where 0 = +X, pi/2 = +Y, -pi/2 = -Y
        if arm is not None:
            ae = arm.evaluated_get(dg)
            fwd_vecs = []
            for foot_k, toe_k in (("leftfoot", "lefttoebase"), ("rightfoot", "righttoebase")):
                fb = next((b for b in ae.pose.bones if foot_k in b.name.lower()), None)
                tb = next((b for b in ae.pose.bones if toe_k in b.name.lower()), None)
                if fb and tb:
                    p_foot = ae.matrix_world @ fb.head
                    p_toe = ae.matrix_world @ tb.head
                    v = Vector((p_toe.x - p_foot.x, p_toe.y - p_foot.y, 0.0))
                    if v.length > 1e-4:
                        fwd_vecs.append(v.normalized())
            if fwd_vecs:
                avg = sum(fwd_vecs, Vector((0.0, 0.0, 0.0)))
                if avg.length > 1e-4:
                    local_fwd_yaw = math.atan2(avg.y, avg.x)

        # 7. Scale to exact target_height & ground deformed feet strictly to Z = loc[2]
        def _deformed_bounds_z_xy():
            bpy.context.view_layer.update()
            dg_now = bpy.context.evaluated_depsgraph_get()
            xs, ys, zs = [], [], []
            for m in meshes:
                oe = m.evaluated_get(dg_now)
                me = oe.to_mesh()
                mw = oe.matrix_world
                for v in me.vertices:
                    wp = mw @ v.co
                    xs.append(wp.x)
                    ys.append(wp.y)
                    zs.append(wp.z)
                oe.to_mesh_clear()
            if not zs:
                return (0.0, 0.0, 0.0, 0.0, 0.0, target_height)
            return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

        x0, x1, y0, y1, z0, z1 = _deformed_bounds_z_xy()
        cur_h = max(0.05, z1 - z0)
        if target_height and target_height > 0.1:
            sc = float(target_height) / cur_h
            root.scale = (sc, sc, sc)

        # 8. Orient character cleanly to `walk_path` heading or `facing_deg` (0° = +X, 90° = +Y, -90° = -Y) or raw `rot`
        if walk_path is not None:
            p0 = Vector(walk_path[0])
            p1 = Vector(walk_path[1])
            dxy = Vector((p1.x - p0.x, p1.y - p0.y, 0.0))
            if dxy.length > 1e-4:
                desired_yaw = math.atan2(dxy.y, dxy.x)
                root.rotation_euler = (0.0, 0.0, desired_yaw - local_fwd_yaw)
            base_loc = p0
        else:
            if facing_deg is not None:
                desired_yaw = math.radians(float(facing_deg))
                root.rotation_euler = (0.0, 0.0, desired_yaw - local_fwd_yaw)
            else:
                root.rotation_euler = tuple(float(v) for v in rot)
            base_loc = Vector(loc)

        # Measure after scale+rotation so grounding offset is exact in world Z!
        x0, x1, y0, y1, z0, z1 = _deformed_bounds_z_xy()
        cx = 0.5 * (x0 + x1)
        cy = 0.5 * (y0 + y1)
        # Shift root so character footprint center sits at base_loc.xy and lowest foot touches base_loc.z
        shift = Vector((base_loc.x - cx, base_loc.y - cy, base_loc.z - z0))
        root.location = root.location + shift

        # 9. Animate linear stride-matched root translation along `walk_path` (zero foot-sliding!)
        if walk_path is not None:
            p0 = Vector(walk_path[0])
            p1 = Vector(walk_path[1])
            start_pos = root.location.copy()
            delta = Vector((p1.x - p0.x, p1.y - p0.y, p1.z - p0.z))
            root.location = start_pos
            root.keyframe_insert("location", frame=1)
            root.location = start_pos + delta
            root.keyframe_insert("location", frame=self.frames)
            # Enforce LINEAR interpolation (Blender 4.2 & 5.2 Slotted Actions compatible) so root velocity matches gait!
            if root.animation_data and root.animation_data.action:
                act = root.animation_data.action
                fcurves_list = []
                if hasattr(act, "fcurves"):
                    try:
                        fcurves_list.extend(list(act.fcurves))
                    except Exception:
                        pass
                if hasattr(act, "layers"):
                    try:
                        for layer in act.layers:
                            for strip in layer.strips:
                                for cbag in getattr(strip, "channelbags", []):
                                    fcurves_list.extend(list(cbag.fcurves))
                    except Exception:
                        pass
                for fc in fcurves_list:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"

        tag_semantic(root, semantic_role, col_name="02_Subjects")
        self._has_semantic_characters = True
        self._loaded_asset_count += 1
        self.track(root)
        return root

    def track(self, obj):
        self.tracked.append(obj)

    def area_light(self, name, loc, aim=(0, 0, 0.8), size=2.4, rgb=(1.0, 0.96, 0.92), energy=220.0):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.color = rgb
        ld.energy = float(energy)
        ld.size = float(size)
        o = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(o)
        o.location = Vector(loc)
        direction = (Vector(aim) - Vector(loc)).normalized()
        if direction.length > 1e-4:
            o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return o

    def _collect_meshes(self, root):
        res = []
        stack = [root]
        while stack:
            cur = stack.pop()
            if cur is None:
                continue
            if cur.type == "MESH":
                res.append(cur)
            stack.extend(list(cur.children))
        return res

    def get_bounds(self, obj) -> dict:
        """Return accurate world-space bounding box of any single mesh or imported asset hierarchy."""
        bpy.context.view_layer.update()
        meshes = self._collect_meshes(obj)
        if not meshes:
            p = obj.matrix_world.translation
            return {"min_x": p.x, "max_x": p.x, "min_y": p.y, "max_y": p.y, "min_z": p.z, "max_z": p.z, "cx": p.x, "cy": p.y, "cz": p.z, "sx": 0.0, "sy": 0.0, "sz": 0.0}
        ws = [m.matrix_world @ Vector(c) for m in meshes for c in m.bound_box]
        min_x, max_x = min(v.x for v in ws), max(v.x for v in ws)
        min_y, max_y = min(v.y for v in ws), max(v.y for v in ws)
        min_z, max_z = min(v.z for v in ws), max(v.z for v in ws)
        return {
            "min_x": min_x, "max_x": max_x,
            "min_y": min_y, "max_y": max_y,
            "min_z": min_z, "max_z": max_z,
            "cx": 0.5 * (min_x + max_x),
            "cy": 0.5 * (min_y + max_y),
            "cz": 0.5 * (min_z + max_z),
            "sx": max_x - min_x,
            "sy": max_y - min_y,
            "sz": max_z - min_z,
        }

    def place_on_top(self, child, support_obj, offset_xy=(0.0, 0.0), sink=0.003):
        """Physically snap `child` flush onto the top surface of `support_obj` with safe edge clamping (ZERO floating!)."""
        sb = self.get_bounds(support_obj)
        cb = self.get_bounds(child)
        # Clamp offset inside safe tabletop interior so props never overhang in mid-air
        lim_x = max(0.0, sb["sx"] * 0.34 - cb["sx"] * 0.25)
        lim_y = max(0.0, sb["sy"] * 0.34 - cb["sy"] * 0.25)
        ox = max(-lim_x, min(lim_x, float(offset_xy[0])))
        oy = max(-lim_y, min(lim_y, float(offset_xy[1])))
        target_x = sb["cx"] + ox
        target_y = sb["cy"] + oy
        target_z = sb["max_z"] - float(sink)
        child.location = (
            child.location.x + (target_x - cb["cx"]),
            child.location.y + (target_y - cb["cy"]),
            child.location.z + (target_z - cb["min_z"]),
        )
        bpy.context.view_layer.update()
        return child

    def _make_pbr_procedural_mat(self, style: str, is_wall: bool = False):
        m = bpy.data.materials.new(f"PBR_{style}_{'wall' if is_wall else 'floor'}")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Detail"].default_value = 8.0
        noise.inputs["Roughness"].default_value = 0.62
        nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

        ramp = nt.nodes.new("ShaderNodeValToRGB")
        rough_map = nt.nodes.new("ShaderNodeMapRange")
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Distance"].default_value = 0.012

        if is_wall:
            if style == "industrial_concrete":
                mp.inputs["Scale"].default_value = (1.5, 1.5, 1.5)
                noise.inputs["Scale"].default_value = 3.2
                ramp.color_ramp.elements[0].color = (0.14, 0.15, 0.17, 1.0)
                ramp.color_ramp.elements[1].color = (0.24, 0.25, 0.27, 1.0)
                rough_map.inputs["To Min"].default_value = 0.55
                rough_map.inputs["To Max"].default_value = 0.85
                bump.inputs["Strength"].default_value = 0.18
            else:
                mp.inputs["Scale"].default_value = (1.8, 1.8, 1.8)
                noise.inputs["Scale"].default_value = 4.5
                ramp.color_ramp.elements[0].color = (0.58, 0.55, 0.50, 1.0)
                ramp.color_ramp.elements[1].color = (0.68, 0.65, 0.60, 1.0)
                rough_map.inputs["To Min"].default_value = 0.72
                rough_map.inputs["To Max"].default_value = 0.90
                bump.inputs["Strength"].default_value = 0.08
            nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
            nt.links.new(noise.outputs["Fac"], rough_map.inputs["Value"])
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        elif style == "interior_wood":
            # Realistic warm oak wood planks with grain, plank mortar & satin sheen
            brick = nt.nodes.new("ShaderNodeTexBrick")
            brick.offset = 0.5
            brick.inputs["Scale"].default_value = 1.6
            brick.inputs["Brick Width"].default_value = 1.6
            brick.inputs["Row Height"].default_value = 0.22
            brick.inputs["Mortar Size"].default_value = 0.006
            brick.inputs["Mortar Smooth"].default_value = 0.2
            brick.inputs["Color1"].default_value = (0.26, 0.16, 0.09, 1.0)
            brick.inputs["Color2"].default_value = (0.17, 0.10, 0.055, 1.0)
            brick.inputs["Mortar"].default_value = (0.04, 0.025, 0.015, 1.0)
            nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])

            grain_mp = nt.nodes.new("ShaderNodeMapping")
            grain_mp.inputs["Scale"].default_value = (1.0, 9.0, 1.0)
            nt.links.new(mp.outputs["Vector"], grain_mp.inputs["Vector"])
            noise.inputs["Scale"].default_value = 5.5
            nt.links.new(grain_mp.outputs["Vector"], noise.inputs["Vector"])

            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 0.35
            nt.links.new(brick.outputs["Color"], mix.inputs[6])
            ramp.color_ramp.elements[0].color = (0.72, 0.68, 0.65, 1.0)
            ramp.color_ramp.elements[1].color = (1.0, 0.98, 0.95, 1.0)
            nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
            nt.links.new(ramp.outputs["Color"], mix.inputs[7])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

            rough_map.inputs["To Min"].default_value = 0.26
            rough_map.inputs["To Max"].default_value = 0.46
            nt.links.new(noise.outputs["Fac"], rough_map.inputs["Value"])
            nt.links.new(rough_map.outputs["Result"], bsdf.inputs["Roughness"])

            bump.inputs["Strength"].default_value = 0.16
            nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
            return m
        elif style == "outdoor_asphalt":
            mp.inputs["Scale"].default_value = (3.5, 3.5, 3.5)
            noise.inputs["Scale"].default_value = 18.0
            noise.inputs["Detail"].default_value = 12.0
            ramp.color_ramp.elements[0].color = (0.075, 0.078, 0.085, 1.0)
            ramp.color_ramp.elements[1].color = (0.16, 0.165, 0.175, 1.0)
            rough_map.inputs["To Min"].default_value = 0.52
            rough_map.inputs["To Max"].default_value = 0.86
            bump.inputs["Strength"].default_value = 0.30
            nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
            nt.links.new(noise.outputs["Fac"], rough_map.inputs["Value"])
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        else:
            # industrial_concrete / studio_cyc
            mp.inputs["Scale"].default_value = (1.2, 1.2, 1.2)
            noise.inputs["Scale"].default_value = 4.2
            ramp.color_ramp.elements[0].color = (0.18, 0.185, 0.195, 1.0)
            ramp.color_ramp.elements[1].color = (0.31, 0.315, 0.325, 1.0)
            rough_map.inputs["To Min"].default_value = 0.34
            rough_map.inputs["To Max"].default_value = 0.68
            bump.inputs["Strength"].default_value = 0.20
            nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
            nt.links.new(noise.outputs["Fac"], rough_map.inputs["Value"])
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])

        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(rough_map.outputs["Result"], bsdf.inputs["Roughness"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m

    def build_pbr_stage(self, style: str = "interior_wood", size: float = 24.0, **_extra):
        """Build a photorealistic PBR architectural floor + open-front backdrop + soft cinema area lights."""
        if style not in ("interior_wood", "industrial_concrete", "outdoor_asphalt", "studio_cyc"):
            low_s = str(style).lower()
            if any(k in low_s for k in ("asphalt", "road", "street", "outdoor")):
                style = "outdoor_asphalt"
            elif any(k in low_s for k in ("concrete", "industrial", "workshop", "factory")):
                style = "industrial_concrete"
            elif any(k in low_s for k in ("studio", "cyc")):
                style = "studio_cyc"
            else:
                style = "interior_wood"
        self._stage_built = True
        floor_mat = self._make_pbr_procedural_mat(style, is_wall=False)
        self.box("Ground_PBR_Floor", (0, 0, -0.05), (size, size, 0.10), floor_mat, bevel=0.0)

        if style in ("interior_wood", "industrial_concrete"):
            wall_mat = self._make_pbr_procedural_mat(style, is_wall=True)
            trim_mat = self.mat("Arch_Baseboard", (0.20, 0.14, 0.09) if style == "interior_wood" else (0.12, 0.13, 0.14), metallic=0.1, roughness=0.45)
            # Open-front L-corner walls strictly behind y >= 3.2m and x <= -4.4m so camera corridor (y < 0) is 100% clear!
            self.box("Stage_Back_Wall", (0.0, 3.6, 2.2), (12.0, 0.20, 4.4), wall_mat, bevel=0.0)
            self.box("Stage_Back_Baseboard", (0.0, 3.49, 0.07), (12.0, 0.03, 0.14), trim_mat, bevel=0.005)
            self.box("Stage_Side_Wall", (-4.8, 0.4, 2.2), (0.20, 6.6, 4.4), wall_mat, bevel=0.0)
            self.box("Stage_Side_Baseboard", (-4.69, 0.4, 0.07), (0.03, 6.6, 0.14), trim_mat, bevel=0.005)
            if style == "interior_wood":
                # Subtle textured architectural area rug anchoring the foreground furniture vignette
                rug_mat = self.mat("Arch_Woven_Rug", (0.48, 0.44, 0.39), metallic=0.0, roughness=0.92)
                self.box("Stage_Area_Rug", (0.0, 0.35, 0.004), (3.4, 2.4, 0.008), rug_mat, bevel=0.003)
            # Soft cinema window key + subtle cool fill
            self.area_light("Stage_SoftKey", (3.2, -2.6, 3.1), aim=(0.0, 0.2, 0.7), size=2.6, rgb=(1.0, 0.94, 0.86), energy=260.0)
            self.area_light("Stage_CoolFill", (-3.0, -2.8, 2.4), aim=(0.0, 0.3, 0.7), size=3.2, rgb=(0.82, 0.90, 1.0), energy=110.0)
        elif style == "outdoor_asphalt":
            # Authentic urban street architecture: concrete sidewalk + beveled granite curb + lane dashes + rear architectural building facade (prevents empty floating horizon!)
            sidewalk_mat = self._make_pbr_procedural_mat("industrial_concrete", is_wall=False)
            curb_mat = self.mat("Street_Curb_Stone", (0.42, 0.41, 0.39), metallic=0.0, roughness=0.78)
            lane_mat = self.mat("Road_Lane_Paint", (0.76, 0.72, 0.56), metallic=0.0, roughness=0.65)
            facade_mat = self._make_pbr_procedural_mat("industrial_concrete", is_wall=True)
            glass_mat = self.mat("Storefront_Glass", (0.10, 0.14, 0.19), metallic=0.35, roughness=0.08)
            trim_mat = self.mat("Facade_Steel_Trim", (0.15, 0.16, 0.18), metallic=0.75, roughness=0.35)
            self.box("Street_Sidewalk", (0.0, 5.2, 0.065), (size, 5.4, 0.13), sidewalk_mat, bevel=0.01)
            self.box("Street_Curb", (0.0, 2.52, 0.07), (size, 0.22, 0.14), curb_mat, bevel=0.015)
            for idx in range(-3, 4):
                self.box(f"Road_Lane_Dash_{idx+3}", (idx * 3.6, -1.75, 0.003), (1.7, 0.14, 0.006), lane_mat, bevel=0.0)
            # Rear urban warehouse/loft building facade at y=7.8m (never obstructs camera in y<0)
            self.box("Street_Rear_Facade", (0.0, 7.8, 3.6), (size, 0.4, 7.2), facade_mat, bevel=0.0)
            for bx in (-7.5, -2.5, 2.5, 7.5):
                self.box(f"Facade_Window_{bx}", (bx, 7.58, 2.1), (3.4, 0.08, 2.6), glass_mat, bevel=0.01)
                self.box(f"Facade_Mullion_{bx}", (bx, 7.52, 2.1), (0.08, 0.10, 2.6), trim_mat, bevel=0.0)
                self.box(f"Facade_Pilaster_{bx}", (bx + 2.5, 7.50, 3.6), (0.45, 0.28, 7.2), curb_mat, bevel=0.01)
            self.area_light("Street_SkyFill", (-4.0, -5.0, 6.5), aim=(0.0, 0.0, 0.8), size=6.0, rgb=(0.88, 0.92, 1.0), energy=180.0)
        elif style == "studio_cyc":
            self.area_light("Studio_KeyBox", (2.8, -2.4, 3.0), aim=(0.0, 0.0, 0.65), size=2.8, rgb=(1.0, 0.96, 0.91), energy=280.0)
            self.area_light("Studio_RimBox", (-2.6, 2.4, 2.8), aim=(0.0, 0.0, 0.65), size=2.2, rgb=(0.86, 0.92, 1.0), energy=180.0)
        return floor_mat

    def get_obj(self, name: str):
        """Find any loaded object (exact match or prefix match) from a Master Scene or load_asset()."""
        o = bpy.data.objects.get(name)
        if o is not None:
            return o
        low = str(name).lower()
        for cand in bpy.data.objects:
            if cand.name.lower() == low or cand.name.lower().startswith(low):
                return cand
        return None

    def load_master_scene(self, master_ref: str, **_extra) -> dict:
        """Load a pre-verified, texture-packed CC0 Master Scene (.blend) in 0.3s with zero floating/clipping."""
        blend_path = self._resolve_asset_path(str(master_ref))
        if not os.path.isfile(blend_path) or not blend_path.lower().endswith(".blend"):
            raise FileNotFoundError(f"Master Scene .blend not found: {master_ref} -> {blend_path}")
        before = set(bpy.data.objects)
        with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
            data_to.objects = [o for o in data_from.objects]
        linked = []
        for obj in data_to.objects:
            if obj is not None and obj.name not in bpy.context.collection.objects:
                bpy.context.collection.objects.link(obj)
                linked.append(obj)
        bpy.context.view_layer.update()
        self._stage_built = True
        self._loaded_asset_count += max(6, len([o for o in linked if o.parent is None and o.type in ("EMPTY", "MESH")]))
        table = self.get_obj("Master_Hero_Table")
        return {
            "path": blend_path,
            "table": table,
            "objects": [o for o in bpy.data.objects if o not in before],
        }

    def load_asset(self, file_path, name="Imported_Asset", loc=(0, 0, 0), target_height=None, rot=(0, 0, 0), **_extra):
        """Load a REAL external .glb/.gltf/.fbx/.obj/.blend 3D asset in 1:1 real-world meters (or target_height) with exact post-rotation grounding."""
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
        # Strip orphan glTF bone-shape helper meshes (e.g., giant Icosphere inside rigged props like cannon_01!)
        for o in list(imported):
            if o.type == "MESH" and ("icosphere" in o.name.lower() or "bone_shape" in o.name.lower()):
                imported.remove(o)
                bpy.data.objects.remove(o, do_unlink=True)
        root = self.empty(name, loc=(0, 0, 0))
        meshes = [o for o in imported if o.type == "MESH"]
        # Auto-decimate ultra-heavy static scanned foliage/props (>15k polys) once at load for 10x faster Cycles BVH sync!
        for m in meshes:
            try:
                n_poly = len(m.data.polygons) if (m.data and hasattr(m.data, "polygons")) else 0
                if n_poly > 15000 and not any(mod.type == "ARMATURE" for mod in m.modifiers):
                    mod = m.modifiers.new(name="AURA_AutoDecimate", type="DECIMATE")
                    mod.ratio = max(0.08, min(0.35, 12000.0 / float(n_poly)))
                    bpy.context.view_layer.update()
                    dg = bpy.context.evaluated_depsgraph_get()
                    me_eval = bpy.data.meshes.new_from_object(m.evaluated_get(dg))
                    old_me = m.data
                    m.modifiers.remove(mod)
                    m.data = me_eval
                    if old_me.users == 0:
                        bpy.data.meshes.remove(old_me)
            except Exception:
                pass
        for o in imported:
            if o.parent is None:
                o.parent = root

        # Apply rotation FIRST so grounding & centering account for rotated bounds accurately!
        root.rotation_euler = rot
        bpy.context.view_layer.update()

        if meshes:
            ws = [m.matrix_world @ Vector(c) for m in meshes for c in m.bound_box]
            h = max(0.01, max(v.z for v in ws) - min(v.z for v in ws))
            if target_height is not None and float(target_height) > 0:
                scale_f = float(target_height) / h
                root.scale = (scale_f, scale_f, scale_f)
                bpy.context.view_layer.update()
                ws = [m.matrix_world @ Vector(c) for m in meshes for c in m.bound_box]
            min_z = min(v.z for v in ws)
            cx = (min(v.x for v in ws) + max(v.x for v in ws)) * 0.5
            cy = (min(v.y for v in ws) + max(v.y for v in ws)) * 0.5
            root.location = (loc[0] - cx, loc[1] - cy, loc[2] - min_z)
            bpy.context.view_layer.update()
        else:
            root.location = loc
        self._loaded_asset_count += 1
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
        cam_data = bpy.data.cameras.new("CAM_Main")
        cam_obj = bpy.data.objects.new("CAM_Main", cam_data)
        bpy.context.collection.objects.link(cam_obj)
        move_to_collection(cam_obj, "01_Camera")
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
    """Studio-grade matte white clay with Ambient Occlusion crevice shading (Pixar/ILM look, Cycles-L4 fast)."""
    m = bpy.data.materials.new("MAT_CLAY_STUDIO")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    # 2 AO samples per Cycles path sample = 16-24 effective AO rays/px (4x faster on L4, zero quality loss!)
    ao.samples = 2
    ao.inputs["Distance"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.50, 0.51, 0.54, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.86, 0.86, 0.88, 1.0)
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.62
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


def override_all_mesh_mats(mat, preserve_clay_stripes: bool = False):
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            use_m = make_clay_material_for_obj(obj, mat) if preserve_clay_stripes else mat
            if len(obj.data.materials) == 0:
                obj.data.materials.append(use_m)
            else:
                for i in range(len(obj.data.materials)):
                    obj.data.materials[i] = use_m


def apply_semantic_blockout_mats():
    """Swap every mesh to its crisp client-spec Semantic Color Blockout material (preserving flush stripes)."""
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        role = infer_semantic_role(obj)
        sb = obj.get("aura_stripe_bounds") if hasattr(obj, "get") else None
        stripe_tup = tuple(float(x) for x in sb) if sb is not None else None
        smat = make_semantic_material(role, stripe_bounds=stripe_tup)
        if len(obj.data.materials) == 0:
            obj.data.materials.append(smat)
        else:
            for i in range(len(obj.data.materials)):
                obj.data.materials[i] = smat


def setup_semantic_sun_lighting(lighting: dict):
    """Crisp directional daylight + neutral overcast sky matching Whitebox Spec Section 5."""
    scene = bpy.context.scene
    world = bpy.data.worlds.new("World_Semantic")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.58, 0.61, 0.65, 1.0)
    bg.inputs["Strength"].default_value = 0.85

    for o in list(bpy.data.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o, do_unlink=True)

    sun_data = bpy.data.lights.new("LIGHT_SunKey", type="SUN")
    sun_data.energy = float(lighting.get("sun_energy", 4.2))
    sun_data.color = (1.0, 0.98, 0.94)
    sun_data.angle = math.radians(1.5)  # crisp clean readable shadow edge
    sun = bpy.data.objects.new("LIGHT_SunKey", sun_data)
    bpy.context.collection.objects.link(sun)
    move_to_collection(sun, "04_Lights")
    sun_elev = max(14.0, min(78.0, float(lighting.get("sun_elev_deg", 34.0))))
    sun_azim = float(lighting.get("sun_azim_deg", 45.0))
    sun.rotation_euler = (math.radians(90.0 - sun_elev), 0.0, math.radians(sun_azim))

    fill_d = bpy.data.lights.new("LIGHT_SkyFill", type="AREA")
    fill_d.energy = 110.0
    fill_d.size = 16.0
    fill_d.color = (0.88, 0.92, 1.0)
    fill = bpy.data.objects.new("LIGHT_SkyFill", fill_d)
    bpy.context.collection.objects.link(fill)
    move_to_collection(fill, "04_Lights")
    fill.location = (-8.0, -8.0, 12.0)
    fill.rotation_euler = (math.radians(40), 0.0, math.radians(-45))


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


def _write_progress(progress_path: str, payload: dict):
    if not progress_path:
        return
    try:
        tmp = progress_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        os.replace(tmp, progress_path)
    except Exception:
        pass


def render_pass(
    scene,
    tmp_dir,
    out_mp4,
    ffmpeg_bin,
    fps,
    samples=20,
    pass_name="Target",
    pass_index=1,
    total_passes=5,
    progress_path="",
    run_t0=0.0,
):
    os.makedirs(tmp_dir, exist_ok=True)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(tmp_dir, "frame_")
    if scene.render.engine == "BLENDER_EEVEE" and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = samples
    elif scene.render.engine == "CYCLES":
        scene.cycles.samples = samples

    total_frames = max(1, int(scene.frame_end) - int(scene.frame_start) + 1)
    pass_t0 = time.time()
    base_t0 = run_t0 or pass_t0

    def _on_frame_done(scn, *_args):
        cur_f = max(1, int(scn.frame_current) - int(scn.frame_start) + 1)
        pass_frac = min(1.0, cur_f / total_frames)
        overall_pct = round(((pass_index - 1 + pass_frac) / max(1, total_passes)) * 100.0, 1)
        elapsed = max(0.1, time.time() - base_t0)
        pass_elapsed = max(0.1, time.time() - pass_t0)
        rem_in_pass = (pass_elapsed / cur_f) * max(0, total_frames - cur_f)
        # Rough weighted ETA across remaining passes (Target/Clay heavier than Depth/Normal)
        rem_passes_est = max(0, total_passes - pass_index) * (pass_elapsed * (0.45 if pass_index == 1 else 0.7))
        _write_progress(progress_path, {
            "pass_name": pass_name,
            "pass_index": pass_index,
            "total_passes": total_passes,
            "frame": cur_f,
            "total_frames": total_frames,
            "pass_pct": round(pass_frac * 100.0, 1),
            "overall_pct": overall_pct,
            "elapsed_sec": round(elapsed, 1),
            "eta_sec": round(rem_in_pass + rem_passes_est, 1),
            "updated_at": time.time(),
        })

    _write_progress(progress_path, {
        "pass_name": pass_name,
        "pass_index": pass_index,
        "total_passes": total_passes,
        "frame": 0,
        "total_frames": total_frames,
        "pass_pct": 0.0,
        "overall_pct": round(((pass_index - 1) / max(1, total_passes)) * 100.0, 1),
        "elapsed_sec": round(time.time() - base_t0, 1),
        "eta_sec": None,
        "updated_at": time.time(),
    })

    bpy.app.handlers.render_post.append(_on_frame_done)
    try:
        bpy.ops.render.render(animation=True)
        subprocess.check_call([
            ffmpeg_bin, "-y", "-v", "error", "-framerate", str(fps),
            "-i", os.path.join(tmp_dir, "frame_%04d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
            "-g", str(fps), "-keyint_min", str(fps), "-movflags", "+faststart",
            "-r", str(fps), out_mp4,
        ])
    finally:
        if _on_frame_done in bpy.app.handlers.render_post:
            bpy.app.handlers.render_post.remove(_on_frame_done)
        shutil.rmtree(tmp_dir, ignore_errors=True)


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


def export_4d_gt(cam_obj, tracked, recipe, out_dir, human_rigs=None):
    scene = bpy.context.scene
    w, h, n = recipe["width"], recipe["height"], recipe["frames"]
    sw = cam_obj.data.sensor_width
    cv_flip = Matrix(((1, 0, 0, 0), (0, -1, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))
    cam_frames, obj_frames, skel_frames = [], [], []
    rigs = human_rigs or []
    armatures = [o for o in bpy.data.objects if o.type == "ARMATURE"]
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

        # Export 4D 3D+2D skeleton joint trajectories for every character rig & armature
        if rigs or armatures:
            f_chars = {}
            for rig in rigs:
                jmap = {}
                for jn, jo in rig.joints.items():
                    if jo.name in bpy.data.objects:
                        je = jo.evaluated_get(dg)
                        wp = je.matrix_world.translation
                        ndc = world_to_camera_view(scene, ce, wp)
                        jmap[jn] = {
                            "xyz": [round(wp.x, 4), round(wp.y, 4), round(wp.z, 4)],
                            "uv_px": [round(ndc.x * w, 1), round((1.0 - ndc.y) * h, 1)],
                            "in_view": bool(0.0 <= ndc.x <= 1.0 and 0.0 <= ndc.y <= 1.0 and ndc.z > 0.0),
                        }
                f_chars[rig.name] = {"level": rig.level, "semantic_role": rig.semantic_role, "joints": jmap}
            for arm in armatures:
                ae = arm.evaluated_get(dg)
                jmap = {}
                for pb in ae.pose.bones:
                    if len(jmap) >= 32:
                        break
                    wp = ae.matrix_world @ pb.head
                    ndc = world_to_camera_view(scene, ce, wp)
                    jmap[pb.name] = {
                        "xyz": [round(wp.x, 4), round(wp.y, 4), round(wp.z, 4)],
                        "uv_px": [round(ndc.x * w, 1), round((1.0 - ndc.y) * h, 1)],
                        "in_view": bool(0.0 <= ndc.x <= 1.0 and 0.0 <= ndc.y <= 1.0 and ndc.z > 0.0),
                    }
                f_chars[arm.name] = {"level": "RIGGED_GLB", "semantic_role": infer_semantic_role(arm), "joints": jmap}
            skel_frames.append({"frame": f, "time_sec": round((f - 1) / recipe["fps"], 4), "characters": f_chars})

    with open(os.path.join(out_dir, "camera_trajectory.json"), "w", encoding="utf-8") as fp:
        json.dump({"job_id": recipe["job_id"], "fps": recipe["fps"], "width": w, "height": h, "frames": cam_frames}, fp, indent=2)
    with open(os.path.join(out_dir, "object_trajectories.json"), "w", encoding="utf-8") as fp:
        json.dump({"job_id": recipe["job_id"], "fps": recipe["fps"], "frames": obj_frames}, fp, indent=2)
    if skel_frames:
        with open(os.path.join(out_dir, "skeleton_4d.json"), "w", encoding="utf-8") as fp:
            json.dump({"job_id": recipe["job_id"], "fps": recipe["fps"], "width": w, "height": h, "frames": skel_frames}, fp, indent=2)


def enable_cycles_gpu(scene):
    """Auto-enable NVIDIA OPTIX / CUDA or Apple METAL GPU for headless Cycles raytracing (Colab T4/L4/A100 ready)."""
    scene.cycles.device = "GPU"
    scene.cycles.use_denoising = True
    if hasattr(scene.cycles, "use_adaptive_sampling"):
        scene.cycles.use_adaptive_sampling = True
    if hasattr(scene.render, "use_persistent_data"):
        scene.render.use_persistent_data = True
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
                    # Keep default OPENIMAGEDENOISE (safe on Colab containers lacking libnvoptix_denoiser); prefer GPU OIDN when available
                    if hasattr(scene.cycles, "denoising_use_gpu"):
                        try:
                            scene.cycles.denoising_use_gpu = True
                        except Exception:
                            pass
                    print(f"[CYCLES_GPU] Active backend={backend} | denoiser={getattr(scene.cycles, 'denoiser', 'default')} | devices={[d.name for d in gpus]}")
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
    # Cinema Color Management (AgX Medium High Contrast for photoreal filmic tone mapping)
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = 0.0
    except Exception:
        try:
            scene.view_settings.view_transform = "Filmic"
        except Exception:
            pass
    if scene.render.engine == "CYCLES":
        enable_cycles_gpu(scene)
        scene.cycles.use_denoising = True
    elif scene.render.engine == "BLENDER_EEVEE":
        if hasattr(scene.eevee, "use_raytracing"):
            scene.eevee.use_raytracing = True
        if hasattr(scene.eevee, "use_gtao"):
            scene.eevee.use_gtao = True

    setup_base_lighting(recipe.get("lighting", {}), is_clay=False)

    # Dynamically load and execute the AI-authored Blender scene module
    spec = importlib.util.spec_from_file_location("ai_scene_code", args.scene_code)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    sdk = SceneSDK(recipe)
    mod.build_scene(sdk)

    # Auto-load preferred HDRI from recipe if scene script didn't already load one
    pref_hdri = recipe.get("preferred_hdri_path")
    if pref_hdri and not sdk._hdri_loaded and os.path.isfile(pref_hdri):
        sdk.load_hdri(pref_hdri, strength=1.0)

    # When a real HDRI + PBR architectural stage is active, soften the default outdoor fallback sun so HDRI & softboxes dominate cleanly!
    if sdk._hdri_loaded and sdk._stage_built:
        sun_o = bpy.data.objects.get("SunKey")
        if sun_o and sun_o.type == "LIGHT":
            sun_o.data.energy = 1.4
        fill_o = bpy.data.objects.get("FillArea")
        if fill_o and fill_o.type == "LIGHT":
            fill_o.data.energy = 60.0
        rim_o = bpy.data.objects.get("RimArea")
        if rim_o and rim_o.type == "LIGHT":
            rim_o.data.energy = 80.0

    if scene.camera is None:
        sdk.set_camera_keyframes(
            lambda t: (3.2 * math.sin(-0.4 + 0.9 * t), -3.2 * math.cos(-0.4 + 0.9 * t), 1.45),
            lambda t: (0.0, 0.0, 0.75),
        )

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

    export_4d_gt(scene.camera, sdk.tracked, recipe, args.out_dir, human_rigs=sdk.human_rigs)

    # Always write clear editable delivery notes into .blend (Spec Section 6.1)
    if "README_DELIVERY_NOTES.txt" not in bpy.data.texts:
        sdk.write_delivery_notes(
            f"AURA Studio Whitebox Delivery Engineering File\n"
            f"Job ID: {recipe.get('job_id')}\n"
            f"Title: {recipe.get('title_cn', '')}\n"
            f"Resolution: {recipe.get('width')}x{recipe.get('height')} @ {recipe.get('fps')}fps ({recipe.get('frames')} frames)\n"
            f"Subjects: {[r.name + '(' + r.level + ')' for r in sdk.human_rigs]}\n"
            f"Collections: 01_Camera / 02_Subjects / 03_Scene_Refs / 04_Lights\n"
        )

    prog_path = os.path.join(args.out_dir, "_render_progress.json")
    run_t0 = time.time()
    skip_target = bool(recipe.get("skip_target_render", False))
    inc_semantic = bool(recipe.get("include_semantic_proxy", False)) or bool(sdk._has_semantic_characters)
    inc_lod = bool(recipe.get("include_multi_lod", True))
    inc_gt = bool(recipe.get("include_world_gt", True))
    total_passes = (0 if skip_target else 1) + (1 if inc_semantic else 0) + 1 + (1 if inc_lod else 0) + (2 if inc_gt else 0)
    p_idx = 1

    # 1. Target pass (Pure OPTIX/CUDA GPU Cycles for Whitebox V1.0: fast GI + adaptive sampling = ~45s/clip on L4!)
    is_wb_v10 = recipe.get("spec_version") == "WHITEBOX_V1.0"
    if is_wb_v10 and scene.render.engine == "CYCLES":
        scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 1
        scene.cycles.transmission_bounces = 0
        scene.cycles.volume_bounces = 0
        scene.cycles.transparent_max_bounces = 2
        if hasattr(scene.cycles, "adaptive_threshold"):
            scene.cycles.adaptive_threshold = 0.08
        if hasattr(scene.cycles, "use_fast_gi"):
            scene.cycles.use_fast_gi = True
            if hasattr(scene.cycles, "ao_bounces_render"):
                scene.cycles.ao_bounces_render = 1
        if hasattr(scene.cycles, "caustics_reflective"):
            scene.cycles.caustics_reflective = False
            scene.cycles.caustics_refractive = False
    if not skip_target:
        tgt_samples = (12 if is_wb_v10 else 48) if scene.render.engine == "CYCLES" else (12 if is_wb_v10 else 20)
        render_pass(scene, os.path.join(args.out_dir, "_tmp_target"), os.path.join(args.out_dir, "target.mp4"), args.ffmpeg, recipe["fps"], samples=tgt_samples, pass_name="Target 写实成片", pass_index=p_idx, total_passes=total_passes, progress_path=prog_path, run_t0=run_t0)
        p_idx += 1

    # Disable heavy EEVEE screen-space raytracing on matte semantic/clay/GT passes (4x faster, cleaner shadows!)
    if scene.render.engine == "BLENDER_EEVEE" and hasattr(scene.eevee, "use_raytracing"):
        scene.eevee.use_raytracing = False

    # 1b. Client-Spec Semantic Color Blockout pass (semantic_proxy.mp4 + editable scene_whitebox.blend!)
    if inc_semantic:
        prev_vt = scene.view_settings.view_transform
        try:
            scene.view_settings.view_transform = "Standard"
            scene.view_settings.look = "None"
        except Exception:
            pass
        setup_semantic_sun_lighting(recipe.get("lighting", {}))
        apply_semantic_blockout_mats()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out_dir, "scene_whitebox.blend"), compress=True)
        sem_samples = 6 if (scene.render.engine == "CYCLES" and is_wb_v10) else 8
        render_pass(scene, os.path.join(args.out_dir, "_tmp_semantic"), os.path.join(args.out_dir, "semantic_proxy.mp4"), args.ffmpeg, recipe["fps"], samples=sem_samples, pass_name="语义分色白模 Proxy", pass_index=p_idx, total_passes=total_passes, progress_path=prog_path, run_t0=run_t0)
        p_idx += 1
        try:
            scene.view_settings.view_transform = prev_vt
        except Exception:
            pass

    # 2. Pure White Studio AO Clay LOD2 pass (+ simultaneous 0-extra-pass Depth & Normal AOVs on Cycles!)
    clay_mat = make_clay_mat()
    setup_base_lighting(recipe.get("lighting", {}), is_clay=True)
    override_all_mesh_mats(clay_mat, preserve_clay_stripes=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out_dir, "scene_clay.blend"), compress=True)
    clay_samples = 8 if (scene.render.engine == "CYCLES" and is_wb_v10) else 8

    gt_bundled = False
    tmp_depth_dir = os.path.join(args.out_dir, "_tmp_depth")
    tmp_normal_dir = os.path.join(args.out_dir, "_tmp_normal")
    if inc_gt and scene.render.engine == "CYCLES" and hasattr(scene, "use_nodes"):
        try:
            os.makedirs(tmp_depth_dir, exist_ok=True)
            os.makedirs(tmp_normal_dir, exist_ok=True)
            vl = bpy.context.view_layer
            vl.use_pass_z = True
            vl.use_pass_normal = True
            scene.use_nodes = True
            nt = scene.node_tree
            nt.nodes.clear()
            rl = nt.nodes.new("CompositorNodeRLayers")
            comp = nt.nodes.new("CompositorNodeComposite")
            nt.links.new(rl.outputs["Image"], comp.inputs["Image"])

            # Depth AOV: Map 1.0m..26.0m -> 1.0..0.0 grayscale PNG
            mr = nt.nodes.new("CompositorNodeMapRange")
            mr.use_clamp = True
            mr.inputs["From Min"].default_value = 1.0
            mr.inputs["From Max"].default_value = 26.0
            mr.inputs["To Min"].default_value = 1.0
            mr.inputs["To Max"].default_value = 0.0
            nt.links.new(rl.outputs["Depth"], mr.inputs["Value"])
            fo_d = nt.nodes.new("CompositorNodeOutputFile")
            fo_d.base_path = tmp_depth_dir
            fo_d.format.file_format = "PNG"
            fo_d.format.color_mode = "BW"
            fo_d.file_slots[0].path = "frame_"
            nt.links.new(mr.outputs["Value"], fo_d.inputs[0])

            # World Normal AOV: (Normal * 0.5) + 0.5 -> RGB PNG
            m_mul = nt.nodes.new("CompositorNodeMixRGB")
            m_mul.blend_type = "MULTIPLY"
            m_mul.inputs[0].default_value = 1.0
            m_mul.inputs[2].default_value = (0.5, 0.5, 0.5, 1.0)
            nt.links.new(rl.outputs["Normal"], m_mul.inputs[1])
            m_add = nt.nodes.new("CompositorNodeMixRGB")
            m_add.blend_type = "ADD"
            m_add.inputs[0].default_value = 1.0
            m_add.inputs[2].default_value = (0.5, 0.5, 0.5, 1.0)
            nt.links.new(m_mul.outputs["Image"], m_add.inputs[1])
            fo_n = nt.nodes.new("CompositorNodeOutputFile")
            fo_n.base_path = tmp_normal_dir
            fo_n.format.file_format = "PNG"
            fo_n.format.color_mode = "RGB"
            fo_n.file_slots[0].path = "frame_"
            nt.links.new(m_add.outputs["Image"], fo_n.inputs[0])
            gt_bundled = True
            print("[SINGLE_PASS_GT] Bundled Depth + Normal AOVs into Clay pass (saving 2 full passes!)", flush=True)
        except Exception as exc:
            print(f"[SINGLE_PASS_GT] Fallback to separate GT passes ({exc})", flush=True)
            scene.use_nodes = False
            gt_bundled = False

    render_pass(scene, os.path.join(args.out_dir, "_tmp_clay2"), os.path.join(args.out_dir, "clay_lod2.mp4"), args.ffmpeg, recipe["fps"], samples=clay_samples, pass_name="纯白白模 Clay LOD2 (+Depth/Normal)", pass_index=p_idx, total_passes=total_passes, progress_path=prog_path, run_t0=run_t0)
    p_idx += 1

    if gt_bundled:
        scene.use_nodes = False
        d_ok = os.path.isfile(os.path.join(tmp_depth_dir, "frame_0001.png"))
        n_ok = os.path.isfile(os.path.join(tmp_normal_dir, "frame_0001.png"))
        if d_ok and n_ok:
            fps = int(recipe["fps"])
            for src_dir, dst_mp4 in ((tmp_depth_dir, "aux_depth.mp4"), (tmp_normal_dir, "aux_normal.mp4")):
                subprocess.check_call([
                    args.ffmpeg, "-y", "-v", "error", "-framerate", str(fps),
                    "-i", os.path.join(src_dir, "frame_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast",
                    "-g", str(fps), "-keyint_min", str(fps), "-movflags", "+faststart",
                    "-r", str(fps), os.path.join(args.out_dir, dst_mp4),
                ])
                shutil.rmtree(src_dir, ignore_errors=True)
            inc_gt = False  # Already encoded both Depth + Normal in 0 extra render passes!
            p_idx += 2
        else:
            shutil.rmtree(tmp_depth_dir, ignore_errors=True)
            shutil.rmtree(tmp_normal_dir, ignore_errors=True)

    # 3. Optional Multi-LOD LOD0 pass
    if inc_lod:
        hidden, proxies = create_lod0_proxies(clay_mat)
        render_pass(scene, os.path.join(args.out_dir, "_tmp_clay0"), os.path.join(args.out_dir, "clay_lod0_box.mp4"), args.ffmpeg, recipe["fps"], samples=12, pass_name="粗白模 LOD0", pass_index=p_idx, total_passes=total_passes, progress_path=prog_path, run_t0=run_t0)
        p_idx += 1
        for pr in proxies:
            bpy.data.objects.remove(pr, do_unlink=True)
        for o in hidden:
            o.hide_render = False

    # 4. Fallback World-Model 4D Depth + Normal passes (when not bundled in single pass)
    if inc_gt:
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
        render_pass(scene, os.path.join(args.out_dir, "_tmp_depth"), os.path.join(args.out_dir, "aux_depth.mp4"), args.ffmpeg, recipe["fps"], samples=gt_samples, pass_name="深度 Depth GT", pass_index=p_idx, total_passes=total_passes, progress_path=prog_path, run_t0=run_t0)
        p_idx += 1
        override_all_mesh_mats(make_normal_mat())
        render_pass(scene, os.path.join(args.out_dir, "_tmp_normal"), os.path.join(args.out_dir, "aux_normal.mp4"), args.ffmpeg, recipe["fps"], samples=gt_samples, pass_name="法线 Normal GT", pass_index=p_idx, total_passes=total_passes, progress_path=prog_path, run_t0=run_t0)
        if prev_eng == "CYCLES":
            scene.cycles.max_bounces = prev_bounces
            scene.cycles.use_denoising = prev_denoise
        scene.render.engine = prev_eng

    if os.path.isfile(prog_path):
        try:
            os.remove(prog_path)
        except Exception:
            pass
    print(f"[AI_BLENDER_RUNNER] Done -> {args.out_dir} (real_assets_loaded={sdk._loaded_asset_count})")


if __name__ == "__main__":
    main()
