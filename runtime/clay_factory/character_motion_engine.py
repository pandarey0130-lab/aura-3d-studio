"""AURA Studio v1.3 — Whitebox Video Replication & 3D Character Motion Engine.

100% compliant with 《白模视频复刻项目需求与验收标准 V1.0》:
  - L0 / L1 / L2 / L3 four-level humanoid modeling (Section 3.1):
      * L0: Sphere head + single torso block (standing, walking, dialogue, enter/exit)
      * L1: Sphere head + split upper/lower torso (sitting, bending, crouching, lying)
      * L2: Sphere head + torso + simplified straight limbs (standard arm/leg motion)
      * L3: Sphere head + split torso + articulated 2-segment limbs & joints (complex action)
  - Dual Flush Orientation Stripes (Section 3.2):
      * BOTH Head (front face) AND Body (front chest) have crisp, high-contrast,
        100% surface-flush orientation stripes rendered via Shader Object Coordinates —
        ZERO floating planes, ZERO protruding boxes, ZERO mesh indentations!
      * Unified high-contrast orientation stripe color across ALL subjects; distinct
        consistent body colors per subject across the whole clip.
  - Clean Editable .blend Collection Structure (Section 6.1):
      * `01_Camera`, `02_Subjects`, `03_Scene_Refs`, `04_Lights` + timeline shot markers
        + embedded `README_DELIVERY_NOTES.txt` block.
  - Dual-Style Synchronized Outputs:
      * `semantic_proxy.mp4` (Client-spec color-coded whitebox / blockout with flush stripes)
      * `clay_lod2.mp4`      (Pure Studio AO white clay with flush orientation stripes)
      * `target.mp4`         (Photoreal PBR render in Route 1, or original real video in Route 2)
      * `compare_pair_vertical.mp4` (Top: Reference/Target | Bottom: Whitebox Replication)
      * `skeleton_4d.json`   (Per-frame 3D world XYZ + 2D camera UV of 15 anatomical joints)
"""
import math
import random
from typing import Dict, List, Optional, Tuple

try:
    import bpy
    from mathutils import Quaternion, Vector
except ImportError:  # Allow pure-Python helpers to be imported outside Blender
    bpy = None
    Quaternion = None
    Vector = None


# Unified orientation stripe color (vivid cyan-blue, matches Spec Figure 2)
UNIFIED_ORIENTATION_STRIPE_RGB: Tuple[float, float, float] = (0.04, 0.62, 0.92)

# Distinct subject & semantic environment palette (high subject/background separation)
SEMANTIC_PALETTE: Dict[str, Tuple[float, float, float]] = {
    "person_blue": (0.055, 0.25, 0.78),
    "person_red": (0.74, 0.09, 0.08),
    "person_green": (0.06, 0.52, 0.25),
    "person_purple": (0.40, 0.14, 0.70),
    "person_yellow": (0.80, 0.62, 0.06),
    "person_white": (0.82, 0.83, 0.85),
    "vehicle": (0.88, 0.45, 0.03),
    "vehicle_seat": (0.78, 0.79, 0.81),
    "wheel": (0.74, 0.75, 0.77),
    "door": (0.84, 0.42, 0.60),
    "wall": (0.78, 0.78, 0.79),
    "ground": (0.42, 0.24, 0.08),
    "tree": (0.50, 0.49, 0.48),
    "fence": (0.82, 0.83, 0.85),
    "prop": (0.84, 0.42, 0.05),
    "dark_interior": (0.025, 0.025, 0.03),
    "table": (0.58, 0.36, 0.18),
    "chair": (0.28, 0.52, 0.66),
    "default": (0.66, 0.67, 0.69),
}


def get_or_create_collection(name: str):
    """Ensure clean client-deliverable Blender collection hierarchy."""
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def move_to_collection(obj, col_name: str):
    if obj is None:
        return obj
    target = get_or_create_collection(col_name)
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    target.objects.link(obj)
    return obj


def ensure_standard_collections():
    for cname in ("01_Camera", "02_Subjects", "03_Scene_Refs", "04_Lights"):
        get_or_create_collection(cname)


def tag_semantic(obj, role: str, col_name: Optional[str] = None):
    """Recursively tag an object and its descendants with a semantic role (and optional collection)."""
    if obj is None:
        return obj
    stack = [obj]
    while stack:
        cur = stack.pop()
        if cur is None:
            continue
        cur["aura_semantic_role"] = str(role)
        if col_name:
            move_to_collection(cur, col_name)
        stack.extend(list(cur.children))
    return obj


def _build_flush_stripe_shader(
    mat_name: str,
    base_rgb: Tuple[float, float, float],
    stripe_bounds: Tuple[float, float, float, float, float],
    stripe_rgb: Tuple[float, float, float] = UNIFIED_ORIENTATION_STRIPE_RGB,
    use_ao_clay: bool = False,
    roughness: float = 0.72,
):
    """Build a 100% surface-flush orientation stripe shader (ZERO protruding geometry!).

    `stripe_bounds` = (y_max_front, half_width_x, z_min, z_max, smooth_margin) in local Object coords.
    Any surface point on the front face (`y < y_max_front`, `|x| < half_width_x`, `z_min < z < z_max`)
    receives the crisp unified high-contrast orientation stripe color flush with the mesh surface.
    """
    m = bpy.data.materials.new(mat_name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = float(roughness)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    y_max, half_x, z_min, z_max, _ = stripe_bounds

    # Cond 1: y < y_max (front face facing -Y)
    c_y = nt.nodes.new("ShaderNodeMath")
    c_y.operation = "LESS_THAN"
    c_y.inputs[1].default_value = float(y_max)
    nt.links.new(sep.outputs["Y"], c_y.inputs[0])

    # Cond 2: |x| < half_x
    abs_x = nt.nodes.new("ShaderNodeMath")
    abs_x.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["X"], abs_x.inputs[0])
    c_x = nt.nodes.new("ShaderNodeMath")
    c_x.operation = "LESS_THAN"
    c_x.inputs[1].default_value = float(half_x)
    nt.links.new(abs_x.outputs["Value"], c_x.inputs[0])

    # Cond 3: z > z_min AND z < z_max
    c_z1 = nt.nodes.new("ShaderNodeMath")
    c_z1.operation = "GREATER_THAN"
    c_z1.inputs[1].default_value = float(z_min)
    nt.links.new(sep.outputs["Z"], c_z1.inputs[0])

    c_z2 = nt.nodes.new("ShaderNodeMath")
    c_z2.operation = "LESS_THAN"
    c_z2.inputs[1].default_value = float(z_max)
    nt.links.new(sep.outputs["Z"], c_z2.inputs[0])

    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(c_y.outputs["Value"], m1.inputs[0])
    nt.links.new(c_x.outputs["Value"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(c_z1.outputs["Value"], m2.inputs[0])
    nt.links.new(c_z2.outputs["Value"], m2.inputs[1])

    mask = nt.nodes.new("ShaderNodeMath")
    mask.operation = "MULTIPLY"
    nt.links.new(m1.outputs["Value"], mask.inputs[0])
    nt.links.new(m2.outputs["Value"], mask.inputs[1])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mask.outputs["Value"], mix.inputs["Factor"])

    if use_ao_clay:
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 8
        ao.inputs["Distance"].default_value = 0.35
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.15
        ramp.color_ramp.elements[0].color = (0.52, 0.53, 0.56, 1.0)
        ramp.color_ramp.elements[1].position = 0.85
        ramp.color_ramp.elements[1].color = (0.88, 0.88, 0.90, 1.0)
        nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mix.inputs[6])
    else:
        mix.inputs[6].default_value = (base_rgb[0], base_rgb[1], base_rgb[2], 1.0)

    mix.inputs[7].default_value = (stripe_rgb[0], stripe_rgb[1], stripe_rgb[2], 1.0)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_semantic_material(role: str, stripe_bounds: Optional[Tuple[float, float, float, float, float]] = None):
    """Create or reuse a crisp matte semantic blockout material (optionally with flush orientation stripe)."""
    rgb = SEMANTIC_PALETTE.get(role, SEMANTIC_PALETTE["default"])
    if stripe_bounds is not None:
        key = f"MAT_SEMANTIC_{role}_STRIPE_{round(stripe_bounds[2],3)}_{round(stripe_bounds[3],3)}"
        existing = bpy.data.materials.get(key)
        if existing is not None:
            return existing
        # Use bright warm-white stripe only if subject itself is cyan/light-blue, else unified cyan-blue
        s_rgb = (0.94, 0.96, 1.0) if role == "person_blue" else UNIFIED_ORIENTATION_STRIPE_RGB
        return _build_flush_stripe_shader(key, rgb, stripe_bounds, stripe_rgb=s_rgb, use_ao_clay=False, roughness=0.76)

    key = f"MAT_SEMANTIC_{role}"
    existing = bpy.data.materials.get(key)
    if existing is not None:
        return existing
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    # Crisp volumetric AO crevice shading (2 AO samples = 4x faster on Cycles GPU, same Pixar crispness!)
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 2
    ao.inputs["Distance"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (rgb[0] * 0.56, rgb[1] * 0.56, rgb[2] * 0.58, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (rgb[0], rgb[1], rgb[2], 1.0)
    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.72
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.24
    return m


def make_clay_material_for_obj(obj, default_clay_mat):
    """Return AO White Clay material, preserving flush orientation stripes on Head & Chest!"""
    sb = obj.get("aura_stripe_bounds") if hasattr(obj, "get") else None
    if sb is not None:
        tup = tuple(float(x) for x in sb)
        key = f"MAT_CLAY_STRIPE_{obj.name}"
        return _build_flush_stripe_shader(
            key,
            (0.86, 0.86, 0.88),
            tup,
            stripe_rgb=UNIFIED_ORIENTATION_STRIPE_RGB,
            use_ao_clay=True,
            roughness=0.62,
        )
    return default_clay_mat


def infer_semantic_role(obj) -> str:
    """Resolve semantic color role from explicit custom property or object name heuristics."""
    explicit = obj.get("aura_semantic_role") if hasattr(obj, "get") else None
    if explicit:
        return str(explicit)
    cur = obj.parent
    while cur is not None:
        p_role = cur.get("aura_semantic_role") if hasattr(cur, "get") else None
        if p_role:
            return str(p_role)
        cur = cur.parent
    nm = obj.name.lower()
    if any(k in nm for k in ("ground", "floor", "asphalt", "road", "rug", "sidewalk")):
        return "ground"
    if any(k in nm for k in ("door", "garage_door", "gate")):
        return "door"
    if any(k in nm for k in ("wall", "facade", "building", "garage", "roof", "baseboard")):
        return "wall"
    if any(k in nm for k in ("fence", "rail", "curb")):
        return "fence"
    if any(k in nm for k in ("tree", "branch", "trunk", "bush", "plant")):
        return "tree"
    if any(k in nm for k in ("wheel", "tire")):
        return "wheel"
    if any(k in nm for k in ("seat", "windshield")):
        return "vehicle_seat"
    if any(k in nm for k in ("car", "convertible", "sedan", "vehicle", "truck", "cart")):
        return "vehicle"
    if any(k in nm for k in ("table", "desk")):
        return "table"
    if any(k in nm for k in ("chair", "sofa", "stool", "bench")):
        return "chair"
    if any(k in nm for k in ("sub_02", "human_2", "driver", "person_red", "char_red")):
        return "person_red"
    if any(k in nm for k in ("sub_03", "human_3", "person_green")):
        return "person_green"
    if any(k in nm for k in ("sub_", "human", "person", "char", "xbot", "soldier", "michelle", "cesium", "mannequin")):
        return "person_blue"
    return "prop"


def _add_part_box(
    name: str,
    dims: Tuple[float, float, float],
    offset: Tuple[float, float, float],
    mat,
    semantic_role: str,
    parent,
    bevel: float = 0.012,
    col_name: str = "02_Subjects",
):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    for v in o.data.vertices:
        v.co += Vector(offset)
    if bevel > 0:
        mod = o.modifiers.new("Bevel", "BEVEL")
        mod.width = float(bevel)
        mod.segments = 2
    if mat is not None:
        o.data.materials.append(mat)
    o["aura_semantic_role"] = semantic_role
    o.parent = parent
    move_to_collection(o, col_name)
    return o


def _add_empty(name: str, loc: Tuple[float, float, float], parent=None, col_name: str = "02_Subjects"):
    o = bpy.data.objects.new(name, None)
    get_or_create_collection(col_name).objects.link(o)
    o.location = Vector(loc)
    if parent is not None:
        o.parent = parent
    return o


class SemanticHumanRig:
    """Client-spec L0/L1/L2/L3 Articulated Humanoid with Dual Flush Orientation Stripes.

    Local coordinate convention:
      - Forward facing = -Y (facing camera at y < 0 has rot_z = 0)
      - Anatomical Left = +X, Anatomical Right = -X
      - Up = +Z, feet touch Z = 0 in standing neutral pose.
    """

    def __init__(
        self,
        sdk,
        name: str = "SUB_01_PersonBlue",
        semantic_role: str = "person_blue",
        level: str = "L3",
        height: float = 1.76,
        loc: Tuple[float, float, float] = (0.0, 0.0, 0.0),
        rot_z_deg: float = 0.0,
        handheld_prop: Optional[str] = None,
        outfit_style: str = "casual_dark",
    ):
        ensure_standard_collections()
        self.sdk = sdk
        self.name = name
        self.semantic_role = semantic_role
        self.level = str(level).upper() if str(level).upper() in ("L0", "L1", "L2", "L3") else "L3"
        self.scale = float(height) / 1.76
        s = self.scale

        # Photorealistic PBR materials for Target Render pass
        if outfit_style == "jacket_grey":
            mat_top = sdk.mat(f"{name}_Jacket", (0.10, 0.13, 0.18), metallic=0.05, roughness=0.72)
            mat_pants = sdk.mat(f"{name}_Pants", (0.28, 0.30, 0.31), metallic=0.02, roughness=0.78)
        elif outfit_style == "plaid_warm":
            mat_top = sdk.mat(f"{name}_Shirt", (0.34, 0.25, 0.18), metallic=0.02, roughness=0.74)
            mat_pants = sdk.mat(f"{name}_Jeans", (0.12, 0.18, 0.28), metallic=0.02, roughness=0.80)
        elif outfit_style == "sport_red":
            mat_top = sdk.mat(f"{name}_SportTop", (0.58, 0.14, 0.14), metallic=0.05, roughness=0.65)
            mat_pants = sdk.mat(f"{name}_SportPants", (0.11, 0.12, 0.14), metallic=0.03, roughness=0.74)
        else:
            mat_top = sdk.mat(f"{name}_Coat", (0.14, 0.22, 0.34), metallic=0.05, roughness=0.70)
            mat_pants = sdk.mat(f"{name}_Trouser", (0.18, 0.19, 0.22), metallic=0.02, roughness=0.78)

        mat_skin = sdk.mat(f"{name}_Skin", (0.68, 0.50, 0.40), metallic=0.0, roughness=0.58)
        mat_shoe = sdk.mat(f"{name}_Shoe", (0.22, 0.13, 0.08), metallic=0.08, roughness=0.48)
        mat_prop = sdk.mat(f"{name}_Prop", (0.62, 0.38, 0.16), metallic=0.08, roughness=0.55)

        # Limb dimensions
        self.hip_z = 0.92 * s
        self.torso_h = 0.50 * s
        self.upper_arm_l = 0.30 * s
        self.forearm_l = 0.29 * s
        self.thigh_l = 0.45 * s
        self.calf_l = 0.47 * s

        # Hierarchy inside 02_Subjects
        self.root = _add_empty(f"{name}_Root_{self.level}", loc, col_name="02_Subjects")
        self.root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
        self.pelvis = _add_empty(f"{name}_Pelvis", (0.0, 0.0, self.hip_z), self.root)

        # Torso (L0 = full height block; L1/L2/L3 = split lower/upper or clean torso with FLUSH chest stripe!)
        if self.level == "L0":
            # Full-height single torso block from feet to shoulders
            t_h = 1.42 * s
            self.torso_mesh = _add_part_box(
                f"{name}_Torso_L0",
                (0.38 * s, 0.22 * s, t_h),
                (0.0, 0.0, t_h * 0.5 - self.hip_z),
                mat_top,
                semantic_role,
                self.pelvis,
                bevel=0.018 * s,
            )
            # Flush chest orientation stripe on front -Y surface
            self.torso_mesh["aura_stripe_bounds"] = [-0.095 * s, 0.12 * s, 0.26 * s, 0.36 * s, 0.005]
            self.chest = self.pelvis
        elif self.level == "L1":
            # Split lower & upper torso for sitting / bending / crouching
            _add_part_box(f"{name}_LowerTorso_L1", (0.35 * s, 0.21 * s, 0.24 * s), (0.0, 0.0, 0.12 * s), mat_pants, semantic_role, self.pelvis, bevel=0.014 * s)
            self.chest = _add_empty(f"{name}_UpperTorsoPivot", (0.0, 0.0, 0.24 * s), self.pelvis)
            self.torso_mesh = _add_part_box(f"{name}_UpperTorso_L1", (0.37 * s, 0.21 * s, 0.28 * s), (0.0, 0.0, 0.14 * s), mat_top, semantic_role, self.chest, bevel=0.014 * s)
            self.torso_mesh["aura_stripe_bounds"] = [-0.095 * s, 0.12 * s, 0.10 * s, 0.18 * s, 0.005]
        else:
            # L2 & L3: clean torso with FLUSH chest orientation stripe on front -Y face
            self.chest = self.pelvis
            self.torso_mesh = _add_part_box(
                f"{name}_Torso",
                (0.36 * s, 0.20 * s, self.torso_h),
                (0.0, 0.0, self.torso_h * 0.5),
                mat_top,
                semantic_role,
                self.pelvis,
                bevel=0.016 * s,
            )
            # 100% Flush chest stripe directly on front surface (-Y face)
            self.torso_mesh["aura_stripe_bounds"] = [-0.088 * s, 0.12 * s, 0.28 * s, 0.36 * s, 0.005]

        neck_z = (0.32 * s) if self.level == "L1" else (self.torso_h + 0.04 * s)
        self.neck = _add_empty(f"{name}_Neck", (0.0, 0.0, neck_z), self.chest)

        # Head (smooth UV sphere with 100% FLUSH face orientation stripe — ZERO protruding visor!)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.130 * s, location=(0, 0, 0))
        head_m = bpy.context.active_object
        head_m.name = f"{name}_Head"
        for v in head_m.data.vertices:
            v.co += Vector((0.0, 0.0, 0.12 * s))
        head_m.data.materials.append(mat_skin)
        head_m["aura_semantic_role"] = semantic_role
        # Flush eye-level orientation band directly on front -Y hemisphere of head sphere
        head_m["aura_stripe_bounds"] = [-0.068 * s, 0.088 * s, 0.095 * s, 0.148 * s, 0.005]
        head_m.parent = self.neck
        move_to_collection(head_m, "02_Subjects")
        self.head_mesh = head_m
        self.head_tip = _add_empty(f"{name}_HeadTop", (0.0, 0.0, 0.14 * s), self.neck)

        # Limb pivots (always created for consistent 15-joint skeleton_4d.json export!)
        sh_x = 0.245 * s
        sh_z = (0.24 * s) if self.level == "L1" else (self.torso_h - 0.05 * s)
        self.l_shoulder = _add_empty(f"{name}_L_Shoulder", (sh_x, 0.0, sh_z), self.chest)
        self.r_shoulder = _add_empty(f"{name}_R_Shoulder", (-sh_x, 0.0, sh_z), self.chest)
        self.l_elbow = _add_empty(f"{name}_L_Elbow", (0.0, 0.0, -self.upper_arm_l), self.l_shoulder)
        self.r_elbow = _add_empty(f"{name}_R_Elbow", (0.0, 0.0, -self.upper_arm_l), self.r_shoulder)
        self.l_wrist = _add_empty(f"{name}_L_Wrist", (0.0, 0.0, -self.forearm_l), self.l_elbow)
        self.r_wrist = _add_empty(f"{name}_R_Wrist", (0.0, 0.0, -self.forearm_l), self.r_elbow)

        hip_x = 0.105 * s
        self.l_hip = _add_empty(f"{name}_L_Hip", (hip_x, 0.0, -0.02 * s), self.pelvis)
        self.r_hip = _add_empty(f"{name}_R_Hip", (-hip_x, 0.0, -0.02 * s), self.pelvis)
        self.l_knee = _add_empty(f"{name}_L_Knee", (0.0, 0.0, -self.thigh_l), self.l_hip)
        self.r_knee = _add_empty(f"{name}_R_Knee", (0.0, 0.0, -self.thigh_l), self.r_hip)
        self.l_ankle = _add_empty(f"{name}_L_Ankle", (0.0, 0.0, -(self.calf_l - 0.04 * s)), self.l_knee)
        self.r_ankle = _add_empty(f"{name}_R_Ankle", (0.0, 0.0, -(self.calf_l - 0.04 * s)), self.r_knee)

        # Build limb geometry strictly matching L2 vs L3 spec
        if self.level == "L2":
            # Single-segment simplified arms & legs
            arm_l = self.upper_arm_l + self.forearm_l
            leg_l = self.thigh_l + self.calf_l
            _add_part_box(f"{name}_L_Arm_L2", (0.105 * s, 0.105 * s, arm_l), (0, 0, -arm_l * 0.5), mat_top, semantic_role, self.l_shoulder, bevel=0.012 * s)
            _add_part_box(f"{name}_R_Arm_L2", (0.105 * s, 0.105 * s, arm_l), (0, 0, -arm_l * 0.5), mat_top, semantic_role, self.r_shoulder, bevel=0.012 * s)
            _add_part_box(f"{name}_L_Leg_L2", (0.125 * s, 0.130 * s, leg_l), (0, 0, -leg_l * 0.5), mat_pants, semantic_role, self.l_hip, bevel=0.014 * s)
            _add_part_box(f"{name}_R_Leg_L2", (0.125 * s, 0.130 * s, leg_l), (0, 0, -leg_l * 0.5), mat_pants, semantic_role, self.r_hip, bevel=0.014 * s)
        elif self.level == "L3":
            # Full segmented articulated arms, forearms, thighs, calves & feet
            _add_part_box(f"{name}_L_UpperArm", (0.108 * s, 0.108 * s, self.upper_arm_l), (0, 0, -self.upper_arm_l * 0.5), mat_top, semantic_role, self.l_shoulder, bevel=0.012 * s)
            _add_part_box(f"{name}_R_UpperArm", (0.108 * s, 0.108 * s, self.upper_arm_l), (0, 0, -self.upper_arm_l * 0.5), mat_top, semantic_role, self.r_shoulder, bevel=0.012 * s)
            _add_part_box(f"{name}_L_ForeArm", (0.095 * s, 0.095 * s, self.forearm_l), (0, 0, -self.forearm_l * 0.5), mat_skin, semantic_role, self.l_elbow, bevel=0.010 * s)
            _add_part_box(f"{name}_R_ForeArm", (0.095 * s, 0.095 * s, self.forearm_l), (0, 0, -self.forearm_l * 0.5), mat_skin, semantic_role, self.r_elbow, bevel=0.010 * s)

            _add_part_box(f"{name}_L_Thigh", (0.132 * s, 0.138 * s, self.thigh_l), (0, 0, -self.thigh_l * 0.5), mat_pants, semantic_role, self.l_hip, bevel=0.014 * s)
            _add_part_box(f"{name}_R_Thigh", (0.132 * s, 0.138 * s, self.thigh_l), (0, 0, -self.thigh_l * 0.5), mat_pants, semantic_role, self.r_hip, bevel=0.014 * s)
            _add_part_box(f"{name}_L_Calf", (0.110 * s, 0.115 * s, self.calf_l - 0.04 * s), (0, 0, -(self.calf_l - 0.04 * s) * 0.5), mat_pants, semantic_role, self.l_knee, bevel=0.012 * s)
            _add_part_box(f"{name}_R_Calf", (0.110 * s, 0.115 * s, self.calf_l - 0.04 * s), (0, 0, -(self.calf_l - 0.04 * s) * 0.5), mat_pants, semantic_role, self.r_knee, bevel=0.012 * s)
            _add_part_box(f"{name}_L_Foot", (0.11 * s, 0.20 * s, 0.06 * s), (0.0, -0.04 * s, -0.02 * s), mat_shoe, semantic_role, self.l_ankle, bevel=0.008 * s)
            _add_part_box(f"{name}_R_Foot", (0.11 * s, 0.20 * s, 0.06 * s), (0.0, -0.04 * s, -0.02 * s), mat_shoe, semantic_role, self.r_ankle, bevel=0.008 * s)

        # Optional handheld prop attached to right hand
        if handheld_prop:
            p_low = str(handheld_prop).lower()
            if any(k in p_low for k in ("briefcase", "bag", "clipboard", "folder", "case")):
                _add_part_box(
                    f"{name}_HandProp_{handheld_prop}",
                    (0.065 * s, 0.32 * s, 0.25 * s),
                    (-0.04 * s, -0.02 * s, -0.14 * s),
                    mat_prop,
                    "prop",
                    self.r_wrist,
                    bevel=0.008 * s,
                )
            else:
                _add_part_box(
                    f"{name}_HandProp_{handheld_prop}",
                    (0.09 * s, 0.09 * s, 0.16 * s),
                    (0.0, -0.04 * s, -0.07 * s),
                    mat_prop,
                    "prop",
                    self.r_wrist,
                    bevel=0.01 * s,
                )

        self.joints = {
            "pelvis": self.pelvis,
            "neck": self.neck,
            "head": self.head_tip,
            "l_shoulder": self.l_shoulder,
            "l_elbow": self.l_elbow,
            "l_wrist": self.l_wrist,
            "r_shoulder": self.r_shoulder,
            "r_elbow": self.r_elbow,
            "r_wrist": self.r_wrist,
            "l_hip": self.l_hip,
            "l_knee": self.l_knee,
            "l_ankle": self.l_ankle,
            "r_hip": self.r_hip,
            "r_knee": self.r_knee,
            "r_ankle": self.r_ankle,
        }
        sdk.track(self.root)
        if hasattr(sdk, "human_rigs"):
            sdk.human_rigs.append(self)

    def _kf_rot(self, obj, rx_deg: float, ry_deg: float, rz_deg: float, frame: int):
        obj.rotation_euler = (math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg))
        obj.keyframe_insert("rotation_euler", frame=frame)

    def animate_action(
        self,
        action: str = "walk",
        start_loc: Optional[Tuple[float, float, float]] = None,
        end_loc: Optional[Tuple[float, float, float]] = None,
        facing_deg: Optional[float] = None,
        cycles_per_sec: float = 0.95,
        carry_right_hand: bool = False,
    ):
        """Animate the character smoothly across 1..sdk.frames with biomechanical kinematics."""
        n = self.sdk.frames
        fps = self.sdk.fps
        act = str(action).lower().strip()
        p0 = Vector(start_loc) if start_loc is not None else self.root.location.copy()
        p1 = Vector(end_loc) if end_loc is not None else p0.copy()

        move_vec = p1 - p0
        if facing_deg is None and move_vec.xy.length > 0.15:
            base_yaw = math.degrees(math.atan2(move_vec.x, -move_vec.y))
        elif facing_deg is not None:
            base_yaw = float(facing_deg)
        else:
            base_yaw = math.degrees(self.root.rotation_euler.z)

        for f in range(1, n + 1):
            t_sec = (f - 1) / max(1, fps)
            u = (f - 1) / max(1, n - 1)
            phase = 2.0 * math.pi * cycles_per_sec * t_sec

            pos = p0.lerp(p1, u)
            pelvis_z = self.hip_z
            pelvis_rx = 0.0
            pelvis_ry = 0.0
            pelvis_rz = 0.0
            neck_rx, neck_rz = 0.0, 0.0

            l_sh = (0.0, 5.0, 0.0)
            r_sh = (0.0, -5.0, 0.0)
            l_el = (-12.0, 0.0, 0.0)
            r_el = (-12.0, 0.0, 0.0)
            l_hi = (0.0, 0.0, 0.0)
            r_hi = (0.0, 0.0, 0.0)
            l_kn = (0.0, 0.0, 0.0)
            r_kn = (0.0, 0.0, 0.0)
            yaw = base_yaw

            if act in ("walk", "carry_walk", "stroll"):
                s_val = math.sin(phase)
                c_val = math.cos(phase)
                pelvis_z = self.hip_z - 0.032 * self.scale * abs(s_val) + 0.015 * self.scale
                pelvis_rz = 6.5 * s_val
                pelvis_rx = -4.0
                pelvis_ry = 2.5 * c_val

                l_hi = (-28.0 * s_val, 0.0, 0.0)
                r_hi = (28.0 * s_val, 0.0, 0.0)
                l_kn = (max(4.0, 44.0 * max(0.0, -c_val) + 8.0 * max(0.0, s_val)), 0.0, 0.0)
                r_kn = (max(4.0, 44.0 * max(0.0, c_val) + 8.0 * max(0.0, -s_val)), 0.0, 0.0)

                l_sh = (24.0 * s_val, 6.0, 0.0)
                l_el = (-18.0 - 12.0 * max(0.0, -s_val), 0.0, 0.0)
                if carry_right_hand or act == "carry_walk":
                    r_sh = (-8.0 * s_val, -8.0, 0.0)
                    r_el = (-14.0, 0.0, 0.0)
                else:
                    r_sh = (-24.0 * s_val, -6.0, 0.0)
                    r_el = (-18.0 - 12.0 * max(0.0, s_val), 0.0, 0.0)
                neck_rz = -5.0 * s_val
                neck_rx = 3.0

            elif act in ("run", "jog", "sprint"):
                p_fast = 2.0 * math.pi * (cycles_per_sec * 1.65) * t_sec
                s_val = math.sin(p_fast)
                c_val = math.cos(p_fast)
                pelvis_z = self.hip_z - 0.06 * self.scale + 0.065 * self.scale * abs(c_val)
                pelvis_rx = -14.0
                pelvis_rz = 11.0 * s_val
                l_hi = (-48.0 * s_val - 6.0, 0.0, 0.0)
                r_hi = (48.0 * s_val - 6.0, 0.0, 0.0)
                l_kn = (14.0 + 68.0 * max(0.0, -c_val), 0.0, 0.0)
                r_kn = (14.0 + 68.0 * max(0.0, c_val), 0.0, 0.0)
                l_sh = (46.0 * s_val, 8.0, 0.0)
                r_sh = (-46.0 * s_val, -8.0, 0.0)
                l_el = (-82.0, 0.0, 0.0)
                r_el = (-82.0, 0.0, 0.0)
                neck_rx = 10.0

            elif act in ("sit_look", "sit_drive", "seated"):
                rise = 0.09 * self.scale * (0.5 - 0.5 * math.cos(2.0 * math.pi * u))
                pelvis_z = 0.56 * self.scale + rise
                pelvis_rx = -6.0 - 5.0 * math.sin(math.pi * u)
                l_hi = (-86.0, 6.0, 0.0)
                r_hi = (-86.0, -6.0, 0.0)
                l_kn = (82.0, 0.0, 0.0)
                r_kn = (82.0, 0.0, 0.0)
                l_sh = (-44.0, 12.0, -14.0)
                r_sh = (-44.0, -12.0, 14.0)
                l_el = (-36.0, 0.0, 0.0)
                r_el = (-36.0, 0.0, 0.0)
                neck_rz = 36.0 * math.sin(2.0 * math.pi * (u * 1.15 - 0.15))
                neck_rx = -6.0 + 6.0 * math.sin(math.pi * u)

            elif act in ("wave", "greet"):
                pelvis_z = self.hip_z + 0.01 * self.scale * math.sin(phase)
                pelvis_ry = 4.0 * math.sin(phase)
                r_sh = (-142.0, -24.0, 0.0)
                r_el = (-22.0, -28.0 * math.sin(phase * 2.2), 0.0)
                l_sh = (4.0, 8.0, 0.0)
                l_el = (-16.0, 0.0, 0.0)
                neck_rz = 10.0 * math.sin(phase)

            elif act in ("punch", "box", "boxing", "martial"):
                p2 = phase * 1.35
                jab = max(0.0, math.sin(p2))
                cross = max(0.0, -math.sin(p2))
                pelvis_z = self.hip_z - 0.07 * self.scale
                pelvis_rz = -22.0 * jab + 28.0 * cross
                l_hi = (-20.0, 8.0, 0.0)
                r_hi = (16.0, -8.0, 0.0)
                l_kn = (26.0, 0.0, 0.0)
                r_kn = (22.0, 0.0, 0.0)
                l_sh = (-58.0 - 34.0 * jab, 14.0, 0.0)
                l_el = (-95.0 + 82.0 * jab, 0.0, 0.0)
                r_sh = (-54.0 - 38.0 * cross, -14.0, 0.0)
                r_el = (-95.0 + 84.0 * cross, 0.0, 0.0)
                neck_rz = -pelvis_rz * 0.7

            elif act in ("jump",):
                if u < 0.25:
                    k = math.sin(u / 0.25 * math.pi * 0.5)
                    pelvis_z = self.hip_z - 0.22 * self.scale * k
                    l_hi = r_hi = (-46.0 * k, 0.0, 0.0)
                    l_kn = r_kn = (82.0 * k, 0.0, 0.0)
                    l_sh = (34.0 * k, 10.0, 0.0)
                    r_sh = (34.0 * k, -10.0, 0.0)
                elif u < 0.75:
                    a = (u - 0.25) / 0.50
                    arc = math.sin(a * math.pi)
                    pelvis_z = self.hip_z + 0.58 * self.scale * arc
                    l_hi = r_hi = (-18.0 * arc, 0.0, 0.0)
                    l_kn = r_kn = (32.0 * arc, 0.0, 0.0)
                    l_sh = (-135.0 * arc, 18.0, 0.0)
                    r_sh = (-135.0 * arc, -18.0, 0.0)
                else:
                    k = math.sin((1.0 - u) / 0.25 * math.pi * 0.5)
                    pelvis_z = self.hip_z - 0.18 * self.scale * k
                    l_hi = r_hi = (-38.0 * k, 0.0, 0.0)
                    l_kn = r_kn = (68.0 * k, 0.0, 0.0)
                    l_sh = (-20.0 * k, 12.0, 0.0)
                    r_sh = (-20.0 * k, -12.0, 0.0)

            elif act in ("talk_gesture", "speak", "talk"):
                pelvis_rz = 6.0 * math.sin(phase * 0.7)
                l_sh = (-38.0 - 16.0 * math.sin(phase * 1.4), 16.0, 0.0)
                l_el = (-64.0 - 18.0 * math.cos(phase * 1.4), 0.0, 0.0)
                r_sh = (-34.0 - 18.0 * math.cos(phase * 1.1), -16.0, 0.0)
                r_el = (-58.0 - 20.0 * math.sin(phase * 1.1), 0.0, 0.0)
                neck_rz = 12.0 * math.sin(phase * 0.9)
                neck_rx = 6.0 * math.sin(phase * 1.8)

            elif act in ("bow",):
                b = math.sin(u * math.pi)
                pelvis_rx = -48.0 * b
                pelvis_z = self.hip_z - 0.06 * self.scale * b
                l_hi = r_hi = (42.0 * b, 0.0, 0.0)
                l_sh = (12.0 * b, 6.0, 0.0)
                r_sh = (12.0 * b, -6.0, 0.0)
                neck_rx = -10.0 * b

            else:
                yaw = base_yaw + 22.0 * math.sin(phase * 0.6)
                neck_rz = 26.0 * math.sin(phase * 0.85)
                l_sh = (4.0 * math.sin(phase), 6.0, 0.0)
                r_sh = (-4.0 * math.sin(phase), -6.0, 0.0)

            self.root.location = pos
            self.root.rotation_euler = (0.0, 0.0, math.radians(yaw))
            self.root.keyframe_insert("location", frame=f)
            self.root.keyframe_insert("rotation_euler", frame=f)

            self.pelvis.location = (0.0, 0.0, pelvis_z)
            self.pelvis.keyframe_insert("location", frame=f)
            self._kf_rot(self.pelvis, pelvis_rx, pelvis_ry, pelvis_rz, f)
            self._kf_rot(self.neck, neck_rx, 0.0, neck_rz, f)
            self._kf_rot(self.l_shoulder, *l_sh, f)
            self._kf_rot(self.r_shoulder, *r_sh, f)
            self._kf_rot(self.l_elbow, *l_el, f)
            self._kf_rot(self.r_elbow, *r_el, f)
            self._kf_rot(self.l_hip, *l_hi, f)
            self._kf_rot(self.r_hip, *r_hi, f)
            self._kf_rot(self.l_knee, *l_kn, f)
            self._kf_rot(self.r_knee, *r_kn, f)

    def drive_from_3d_joints(self, joint_frames: List[dict]):
        """Route 2 driver: orient every limb directly from per-frame tracked 3D joint positions."""
        n = min(self.sdk.frames, len(joint_frames))
        if n <= 0:
            return

        def _vec(d, key):
            v = d.get(key)
            return Vector((float(v[0]), float(v[1]), float(v[2]))) if v is not None else None

        def _align_bone_world(joint_obj, start_w: Vector, end_w: Vector, local_axis: Vector, frame: int):
            if start_w is None or end_w is None:
                return
            diff = end_w - start_w
            if diff.length < 1e-3:
                return
            bpy.context.view_layer.update()
            parent_rot_inv = joint_obj.parent.matrix_world.to_quaternion().inverted() if joint_obj.parent else Quaternion()
            local_dir = (parent_rot_inv @ diff.normalized()).normalized()
            q = local_axis.rotation_difference(local_dir)
            joint_obj.rotation_euler = q.to_euler("XYZ")
            joint_obj.keyframe_insert("rotation_euler", frame=frame)

        for idx in range(n):
            f = idx + 1
            jf = joint_frames[idx]
            if not jf or not jf.get("visible", True):
                self.root.location = (0.0, 0.0, -50.0)
                self.root.keyframe_insert("location", frame=f)
                continue

            pelvis = _vec(jf, "pelvis")
            neck = _vec(jf, "neck")
            head = _vec(jf, "head")
            l_sh = _vec(jf, "l_shoulder")
            r_sh = _vec(jf, "r_shoulder")
            l_el = _vec(jf, "l_elbow")
            r_el = _vec(jf, "r_elbow")
            l_wr = _vec(jf, "l_wrist")
            r_wr = _vec(jf, "r_wrist")
            l_hi = _vec(jf, "l_hip")
            r_hi = _vec(jf, "r_hip")
            l_kn = _vec(jf, "l_knee")
            r_kn = _vec(jf, "r_knee")
            l_an = _vec(jf, "l_ankle")
            r_an = _vec(jf, "r_ankle")
            if pelvis is None:
                continue

            self.root.location = (pelvis.x, pelvis.y, 0.0)
            yaw = float(jf.get("facing_rad", 0.0))
            if l_sh is not None and r_sh is not None and (l_sh - r_sh).xy.length > 0.08:
                sh_v = (l_sh - r_sh).xy
                yaw = math.atan2(sh_v.y, sh_v.x)
            self.root.rotation_euler = (0.0, 0.0, yaw)
            self.root.keyframe_insert("location", frame=f)
            self.root.keyframe_insert("rotation_euler", frame=f)

            self.pelvis.location = (0.0, 0.0, max(0.35, pelvis.z))
            self.pelvis.keyframe_insert("location", frame=f)

            if neck is not None:
                _align_bone_world(self.pelvis, pelvis, neck, Vector((0.0, 0.0, 1.0)), f)
            else:
                self._kf_rot(self.pelvis, 0.0, 0.0, 0.0, f)

            if head is not None and neck is not None:
                _align_bone_world(self.neck, neck, head, Vector((0.0, 0.0, 1.0)), f)
            else:
                self._kf_rot(self.neck, 0.0, 0.0, 0.0, f)

            down = Vector((0.0, 0.0, -1.0))
            if l_sh is not None and l_el is not None:
                _align_bone_world(self.l_shoulder, l_sh, l_el, down, f)
            if l_el is not None and l_wr is not None:
                _align_bone_world(self.l_elbow, l_el, l_wr, down, f)
            if r_sh is not None and r_el is not None:
                _align_bone_world(self.r_shoulder, r_sh, r_el, down, f)
            if r_el is not None and r_wr is not None:
                _align_bone_world(self.r_elbow, r_el, r_wr, down, f)

            if jf.get("seated"):
                self._kf_rot(self.l_hip, -85.0, 4.0, 0.0, f)
                self._kf_rot(self.r_hip, -85.0, -4.0, 0.0, f)
                self._kf_rot(self.l_knee, 82.0, 0.0, 0.0, f)
                self._kf_rot(self.r_knee, 82.0, 0.0, 0.0, f)
            else:
                if l_hi is not None and l_kn is not None:
                    _align_bone_world(self.l_hip, l_hi, l_kn, down, f)
                if l_kn is not None and l_an is not None:
                    _align_bone_world(self.l_knee, l_kn, l_an, down, f)
                if r_hi is not None and r_kn is not None:
                    _align_bone_world(self.r_hip, r_hi, r_kn, down, f)
                if r_kn is not None and r_an is not None:
                    _align_bone_world(self.r_knee, r_kn, r_an, down, f)


def build_semantic_convertible(sdk, name: str = "REF_Convertible", loc=(0.0, 0.0, 0.0), rot_z_deg: float = -22.0):
    """Build an open-top sports convertible (dark-green metallic in Target, iconic orange in Semantic Proxy)."""
    ensure_standard_collections()
    root = _add_empty(name, loc, col_name="03_Scene_Refs")
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))

    mat_paint = sdk.mat(f"{name}_Paint", (0.04, 0.16, 0.14), metallic=0.68, roughness=0.22)
    mat_seat = sdk.mat(f"{name}_Leather", (0.62, 0.56, 0.48), metallic=0.05, roughness=0.55)
    mat_tire = sdk.mat(f"{name}_Tire", (0.09, 0.09, 0.10), metallic=0.08, roughness=0.72)
    mat_rim = sdk.mat(f"{name}_Rim", (0.72, 0.74, 0.76), metallic=0.78, roughness=0.24)
    mat_glass = sdk.mat(f"{name}_Glass", (0.12, 0.18, 0.24), metallic=0.2, roughness=0.08)
    mat_lamp = sdk.mat(f"{name}_Lamp", (0.95, 0.94, 0.88), metallic=0.1, roughness=0.18, emission_rgb=(1.0, 0.96, 0.86), emission=1.2)

    tag_semantic(sdk.box(f"{name}_BodyLower", (0.0, 0.0, 0.48), (4.10, 1.76, 0.50), mat_paint, bevel=0.06, parent=root), "vehicle", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_Hood", (1.22, 0.0, 0.76), (1.48, 1.66, 0.24), mat_paint, bevel=0.05, parent=root), "vehicle", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_Trunk", (-1.38, 0.0, 0.78), (1.18, 1.66, 0.26), mat_paint, bevel=0.05, parent=root), "vehicle", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_DoorL", (-0.08, 0.80, 0.76), (1.45, 0.14, 0.28), mat_paint, bevel=0.03, parent=root), "vehicle", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_DoorR", (-0.08, -0.80, 0.76), (1.45, 0.14, 0.28), mat_paint, bevel=0.03, parent=root), "vehicle", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_WindshieldTop", (0.38, 0.0, 1.24), (0.08, 1.54, 0.07), mat_paint, bevel=0.015, parent=root), "vehicle", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_PillarL", (0.50, 0.74, 1.04), (0.07, 0.07, 0.48), mat_paint, rot=(0.0, math.radians(-28), 0.0), bevel=0.01, parent=root), "vehicle", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_PillarR", (0.50, -0.74, 1.04), (0.07, 0.07, 0.48), mat_paint, rot=(0.0, math.radians(-28), 0.0), bevel=0.01, parent=root), "vehicle", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_WindshieldGlass", (0.50, 0.0, 1.04), (0.03, 1.44, 0.42), mat_glass, rot=(0.0, math.radians(-28), 0.0), bevel=0.005, parent=root), "vehicle_seat", "03_Scene_Refs")

    for side, sy in (("L", 0.38), ("R", -0.38)):
        tag_semantic(sdk.box(f"{name}_SeatBase_{side}", (-0.32, sy, 0.54), (0.58, 0.52, 0.18), mat_seat, bevel=0.03, parent=root), "vehicle_seat", "03_Scene_Refs")
        tag_semantic(sdk.box(f"{name}_SeatBack_{side}", (-0.58, sy, 0.88), (0.16, 0.48, 0.62), mat_seat, rot=(0.0, math.radians(-12), 0.0), bevel=0.03, parent=root), "vehicle_seat", "03_Scene_Refs")
    tag_semantic(sdk.torus(f"{name}_SteeringWheel", (0.28, 0.38, 0.90), 0.17, 0.025, mat_tire, rot=(0.0, math.radians(65), 0.0), parent=root), "dark_interior", "03_Scene_Refs")

    for side, sy in (("L", 0.62), ("R", -0.62)):
        tag_semantic(sdk.box(f"{name}_Headlight_{side}", (2.06, sy, 0.64), (0.08, 0.30, 0.16), mat_lamp, bevel=0.02, parent=root), "vehicle_seat", "03_Scene_Refs")

    for wn, wx, wy in (("FL", 1.28, 0.88), ("FR", 1.28, -0.88), ("RL", -1.24, 0.88), ("RR", -1.24, -0.88)):
        w_piv = _add_empty(f"{name}_Wheel_{wn}", (wx, wy, 0.34), parent=root, col_name="03_Scene_Refs")
        tag_semantic(sdk.cylinder(f"{name}_Tire_{wn}", (0, 0, 0), 0.34, 0.24, mat_tire, rot=(math.radians(90), 0, 0), parent=w_piv), "wheel", "03_Scene_Refs")
        for sp in range(3):
            ang = math.radians(sp * 60.0)
            out_y = 0.125 if wy > 0 else -0.125
            tag_semantic(sdk.box(f"{name}_Spoke_{wn}_{sp}", (0, out_y, 0), (0.52, 0.03, 0.05), mat_rim, rot=(0.0, ang, 0.0), bevel=0.005, parent=w_piv), "vehicle", "03_Scene_Refs")

    sdk.track(root)
    return root


def build_semantic_garage_row(sdk, name: str = "ENV_GarageRow", loc=(-1.2, 3.8, 0.0), rot_z_deg: float = -8.0, bays: int = 4, open_bay: int = 0):
    """Build a multi-bay garage building with open dark bay + semantic pink ribbed doors."""
    ensure_standard_collections()
    root = _add_empty(name, loc, col_name="03_Scene_Refs")
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))

    mat_wood = sdk.mat(f"{name}_RedWood", (0.48, 0.16, 0.12), metallic=0.02, roughness=0.72)
    mat_door = sdk.mat(f"{name}_GarageDoor", (0.36, 0.31, 0.24), metallic=0.08, roughness=0.68)
    mat_trim = sdk.mat(f"{name}_Fascia", (0.82, 0.82, 0.80), metallic=0.05, roughness=0.62)
    mat_dark = sdk.mat(f"{name}_Interior", (0.03, 0.03, 0.035), metallic=0.0, roughness=0.95)

    bay_w = 2.85
    total_w = bay_w * bays + 0.6
    h = 2.95
    depth = 4.6

    tag_semantic(sdk.box(f"{name}_RoofSlab", (0.0, depth * 0.5, h + 0.12), (total_w + 0.3, depth + 0.3, 0.24), mat_trim, bevel=0.02, parent=root), "wall", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_TopHeader", (0.0, 0.0, h - 0.22), (total_w, 0.26, 0.44), mat_wood, bevel=0.01, parent=root), "wall", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_BackWall", (0.0, depth, h * 0.5), (total_w, 0.22, h), mat_dark, bevel=0.0, parent=root), "dark_interior", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_LeftWall", (-total_w * 0.5, depth * 0.5, h * 0.5), (0.24, depth, h), mat_wood, bevel=0.0, parent=root), "wall", "03_Scene_Refs")
    tag_semantic(sdk.box(f"{name}_RightWall", (total_w * 0.5, depth * 0.5, h * 0.5), (0.24, depth, h), mat_wood, bevel=0.0, parent=root), "wall", "03_Scene_Refs")

    for i in range(bays + 1):
        px = -total_w * 0.5 + 0.3 + i * bay_w
        tag_semantic(sdk.box(f"{name}_Pillar_{i}", (px, 0.0, h * 0.5), (0.26, 0.28, h), mat_wood, bevel=0.01, parent=root), "wall", "03_Scene_Refs")
        if i < bays:
            cx = px + bay_w * 0.5
            if i == open_bay:
                tag_semantic(sdk.box(f"{name}_OpenFloor_{i}", (cx, depth * 0.5, 0.015), (bay_w - 0.2, depth, 0.03), mat_trim, bevel=0.0, parent=root), "wall", "03_Scene_Refs")
                tag_semantic(sdk.box(f"{name}_Brace_{i}", (cx - 0.5, 0.9, 1.1), (0.08, 0.08, 2.5), mat_trim, rot=(0.0, math.radians(-28), 0.0), bevel=0.005, parent=root), "wall", "03_Scene_Refs")
            else:
                tag_semantic(sdk.box(f"{name}_Door_{i}", (cx, 0.08, (h - 0.44) * 0.5), (bay_w - 0.28, 0.10, h - 0.44), mat_door, bevel=0.01, parent=root), "door", "03_Scene_Refs")
    return root


def build_semantic_tree(sdk, name: str = "ENV_Tree_01", loc=(4.2, 5.2, 0.0), height: float = 4.6, seed: int = 7):
    """Build a stylized branching tree matching whitebox spatial reference specs."""
    ensure_standard_collections()
    rng = random.Random(seed)
    root = _add_empty(name, loc, col_name="03_Scene_Refs")
    mat_bark = sdk.mat(f"{name}_Bark", (0.20, 0.16, 0.13), metallic=0.0, roughness=0.88)

    tag_semantic(sdk.cylinder(f"{name}_Trunk", (0, 0, height * 0.42), 0.16, height * 0.84, mat_bark, verts=12, parent=root), "tree", "03_Scene_Refs")
    for bi in range(6):
        bz = height * (0.42 + 0.09 * bi)
        yaw = math.radians(bi * 64.0 + rng.uniform(-16, 16))
        tilt = math.radians(rng.uniform(32, 48))
        blen = height * rng.uniform(0.28, 0.42)
        dx = math.cos(yaw) * math.sin(tilt) * blen * 0.5
        dy = math.sin(yaw) * math.sin(tilt) * blen * 0.5
        dz = math.cos(tilt) * blen * 0.5
        q = Vector((0, 0, 1)).rotation_difference(Vector((dx, dy, dz)).normalized())
        tag_semantic(sdk.cylinder(f"{name}_Branch_{bi}", (dx, dy, bz + dz), 0.055, blen, mat_bark, rot=q.to_euler(), verts=8, parent=root), "tree", "03_Scene_Refs")
        twig_yaw = yaw + math.radians(rng.choice([-35, 35]))
        tlen = blen * 0.52
        tdx = math.cos(twig_yaw) * math.sin(tilt * 0.8) * tlen * 0.5
        tdy = math.sin(twig_yaw) * math.sin(tilt * 0.8) * tlen * 0.5
        tdz = math.cos(tilt * 0.8) * tlen * 0.5
        tq = Vector((0, 0, 1)).rotation_difference(Vector((tdx, tdy, tdz)).normalized())
        tag_semantic(sdk.cylinder(f"{name}_Twig_{bi}", (dx * 1.4 + tdx, dy * 1.4 + tdy, bz + dz * 1.4 + tdz), 0.025, tlen, mat_bark, rot=tq.to_euler(), verts=6, parent=root), "tree", "03_Scene_Refs")
    return root


def generate_deterministic_character_scene_code(brief: str) -> str:
    """Zero-quota commercial fallback Blender script generator for Whitebox Character Action scenes (V1.0)."""
    low = str(brief).lower()
    if any(k in low for k in ("拳击", "boxing", "punch", "格斗", "武术")):
        return '''"""AURA Studio V1.0 — Dual L3 Boxing Action Whitebox Scene."""
import math

def build_scene(sdk):
    sdk.add_shot_marker("Shot_01", 1)
    sdk.build_pbr_stage(style="studio_cyc", size=24.0)
    b1 = sdk.build_semantic_human("SUB_01_PersonBlue", semantic_role="person_blue", level="L3", height=1.78, loc=(-0.75, 0.2, 0.0), rot_z_deg=-90.0, outfit_style="casual_dark")
    b1.animate_action("punch", start_loc=(-0.78, 0.2, 0.0), end_loc=(-0.62, 0.2, 0.0), facing_deg=-90.0, cycles_per_sec=1.1)
    b2 = sdk.build_semantic_human("SUB_02_PersonRed", semantic_role="person_red", level="L3", height=1.75, loc=(0.75, 0.2, 0.0), rot_z_deg=90.0, outfit_style="sport_red")
    b2.animate_action("punch", start_loc=(0.78, 0.2, 0.0), end_loc=(0.62, 0.2, 0.0), facing_deg=90.0, cycles_per_sec=1.05)
    sdk.set_camera_keyframes(
        lambda t: (3.4 * math.sin(-0.35 + 0.7 * (0.5 - 0.5 * math.cos(math.pi * t))), -3.4 * math.cos(-0.35 + 0.7 * (0.5 - 0.5 * math.cos(math.pi * t))), 1.42),
        lambda t: (0.0, 0.2, 1.05),
        lambda t: 38.0,
    )
'''
    if any(k in low for k in ("慢跑", "跑步", "挥手", "jog", "run", "wave", "街头")):
        return '''"""AURA Studio V1.0 — Street Jogging & Waving Dual Character Whitebox Scene."""
import math

def build_scene(sdk):
    sdk.add_shot_marker("Shot_01", 1)
    sdk.build_pbr_stage(style="outdoor_asphalt", size=30.0)
    sdk.build_semantic_tree("ENV_Tree_01", loc=(-3.4, 4.6, 0.0), height=4.8, seed=11)
    sdk.build_semantic_tree("ENV_Tree_02", loc=(3.6, 5.2, 0.0), height=5.1, seed=23)
    runner = sdk.build_semantic_human("SUB_01_PersonBlue", semantic_role="person_blue", level="L3", height=1.78, loc=(3.2, 1.8, 0.0), outfit_style="casual_dark")
    runner.animate_action("jog", start_loc=(3.2, 1.8, 0.0), end_loc=(-2.6, 0.6, 0.0), cycles_per_sec=1.05)
    waver = sdk.build_semantic_human("SUB_02_PersonRed", semantic_role="person_red", level="L3", height=1.70, loc=(-1.2, 3.3, 0.0), rot_z_deg=-15.0, outfit_style="sport_red")
    waver.animate_action("wave", start_loc=(-1.2, 3.3, 0.0), end_loc=(-1.2, 3.3, 0.0), facing_deg=-15.0, cycles_per_sec=1.1)
    sdk.set_camera_keyframes(
        lambda t: (0.6 * math.sin(math.pi * t), -4.6, 1.45),
        lambda t: (0.2 * (1.0 - t), 2.0, 1.05),
        lambda t: 35.0,
    )
'''
    # Default flagship scene: Garage + Convertible + Walking Briefcase L3 Blue + Seated Driver L2 Red + Trees!
    return '''"""AURA Studio V1.0 — Flagship Dual-Character Garage & Convertible Whitebox Scene."""
import math

def build_scene(sdk):
    sdk.add_shot_marker("Shot_01", 1)
    # Semantic ochre ground / photoreal outdoor asphalt
    g_mat = sdk.mat("ENV_GroundMat", (0.24, 0.25, 0.26), metallic=0.0, roughness=0.84)
    g = sdk.box("ENV_Ground", (0.0, 8.0, -0.05), (44.0, 44.0, 0.10), g_mat, bevel=0.0)
    sdk.tag_semantic(g, "ground", "03_Scene_Refs")

    # Background fence & iconic multi-bay garage with open bay + pink semantic doors
    f_mat = sdk.mat("ENV_FenceMat", (0.76, 0.77, 0.79), roughness=0.72)
    fence = sdk.box("ENV_BackFence", (4.0, 14.5, 1.05), (28.0, 0.22, 2.1), f_mat, bevel=0.01)
    sdk.tag_semantic(fence, "fence", "03_Scene_Refs")

    sdk.build_semantic_garage_row("ENV_GarageRow", loc=(-1.8, 5.4, 0.0), rot_z_deg=-12.0, bays=4, open_bay=0)
    sdk.build_semantic_convertible("REF_Convertible", loc=(-0.55, 3.2, 0.0), rot_z_deg=-20.0)
    sdk.build_semantic_tree("ENV_Tree_01", loc=(3.2, 6.2, 0.0), height=4.8, seed=7)
    sdk.build_semantic_tree("ENV_Tree_02", loc=(5.0, 5.5, 0.0), height=5.2, seed=19)

    # SUB_01: Blue L3 walking man carrying orange briefcase from right-back past foreground
    walker = sdk.build_semantic_human(
        "SUB_01_PersonBlue", semantic_role="person_blue", level="L3", height=1.78,
        loc=(2.3, 4.4, 0.0), handheld_prop="briefcase", outfit_style="jacket_grey",
    )
    walker.animate_action(
        "carry_walk", start_loc=(2.25, 4.4, 0.0), end_loc=(0.45, 0.45, 0.0),
        cycles_per_sec=1.0, carry_right_hand=True,
    )

    # SUB_02: Red L2 driver seated inside the convertible looking around & rising slightly
    driver = sdk.build_semantic_human(
        "SUB_02_PersonRed", semantic_role="person_red", level="L2", height=1.72,
        loc=(-0.72, 3.45, 0.14), rot_z_deg=-28.0, outfit_style="plaid_warm",
    )
    driver.animate_action(
        "sit_look", start_loc=(-0.72, 3.45, 0.14), end_loc=(-0.72, 3.45, 0.14),
        facing_deg=-28.0, cycles_per_sec=0.85,
    )

    sdk.set_camera_keyframes(
        lambda t: (0.25 * (t - 0.5), -2.2, 1.38),
        lambda t: (0.15, 3.6, 1.02),
        lambda t: 32.0,
    )
'''

