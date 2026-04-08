"""
api/module_registry.py — Central registry for all MechaWorks calculation modules.
The sidebar, dispatcher, and workspace all read exclusively from this registry.
Adding a new module requires only registering it here and creating its file.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class ModuleEntry:
    """Metadata record for a single calculation module."""
    path: str           # e.g. "structural.beams.simply_supported_beam"
    domain: str         # top-level domain key
    category: str       # sub-category label
    name: str           # human-readable display name
    description: str    # one-line description shown in placeholder tab
    status: str = "placeholder"   # "placeholder" | "active"


class ModuleRegistry:
    """
    Singleton-style registry that holds metadata for every module in the platform.
    The UI reads this to build navigation; the dispatcher reads it to route calls.
    """

    def __init__(self) -> None:
        self._registry: Dict[str, ModuleEntry] = {}
        self._register_all()

    # ── Public API ──────────────────────────────────────────────────────────

    def get_module(self, path: str) -> Optional[ModuleEntry]:
        return self._registry.get(path)

    def list_domain(self, domain: str) -> List[ModuleEntry]:
        return [e for e in self._registry.values() if e.domain == domain]

    def list_all(self) -> List[ModuleEntry]:
        return list(self._registry.values())

    def is_active(self, path: str) -> bool:
        entry = self._registry.get(path)
        return entry is not None and entry.status == "active"

    def domains(self) -> List[str]:
        seen: List[str] = []
        for e in self._registry.values():
            if e.domain not in seen:
                seen.append(e.domain)
        return seen

    def categories_for_domain(self, domain: str) -> List[str]:
        seen: List[str] = []
        for e in self._registry.values():
            if e.domain == domain and e.category not in seen:
                seen.append(e.category)
        return seen

    def modules_for_category(self, domain: str, category: str) -> List[ModuleEntry]:
        return [e for e in self._registry.values()
                if e.domain == domain and e.category == category]

    # ── Internal Registration ────────────────────────────────────────────────

    def _reg(self, path: str, domain: str, category: str, name: str, desc: str) -> None:
        self._registry[path] = ModuleEntry(path, domain, category, name, desc)

    def _register_all(self) -> None:
        # ── STRUCTURAL ──────────────────────────────────────────────────────
        self._reg("structural.beams.simply_supported_beam",  "Structural", "Beams", "Simply Supported Beam", "Bending, shear, deflection for a simply supported beam under point/UDL loads.")
        self._reg("structural.beams.cantilever_beam",        "Structural", "Beams", "Cantilever Beam",        "Cantilever beam under tip or distributed load – stress and deflection checks.")
        self._reg("structural.beams.continuous_beam",        "Structural", "Beams", "Continuous Beam",        "Multi-span continuous beam analysis using three-moment theorem.")
        self._reg("structural.beams.composite_beam",         "Structural", "Beams", "Composite Beam",         "Steel-concrete composite beam section properties and capacity checks.")
        self._reg("structural.beams.beam_on_elastic_foundation", "Structural", "Beams", "Beam on Elastic Foundation", "Winkler foundation model for beams on continuous elastic support.")
        self._reg("structural.columns.axial_compression",    "Structural", "Columns", "Axial Compression",    "Column capacity under pure axial compressive load.")
        self._reg("structural.columns.buckling_euler",       "Structural", "Columns", "Euler Buckling",       "Elastic buckling load and critical slenderness ratio per Euler.")
        self._reg("structural.columns.eccentrically_loaded_column", "Structural", "Columns", "Eccentrically Loaded Column", "Combined axial + bending interaction check.")
        self._reg("structural.columns.slenderness_check",   "Structural", "Columns", "Slenderness Check",    "Slenderness ratio verification against standard limits.")
        self._reg("structural.connections.bolted_connection","Structural", "Connections", "Bolted Connection", "Bolt group capacity for shear and tension.")
        self._reg("structural.connections.welded_connection","Structural", "Connections", "Welded Connection", "Fillet and butt weld group capacity.")
        self._reg("structural.connections.base_plate",       "Structural", "Connections", "Base Plate",        "Column base plate design under axial + moment.")
        self._reg("structural.connections.gusset_plate",     "Structural", "Connections", "Gusset Plate",      "Truss gusset plate tension/compression/shear checks.")
        self._reg("structural.connections.end_plate",        "Structural", "Connections", "End Plate",         "Moment end-plate connection design.")
        self._reg("structural.connections.shear_tab",        "Structural", "Connections", "Shear Tab",         "Shear tab (single-plate) connection capacity.")
        self._reg("structural.frames.portal_frame",          "Structural", "Frames", "Portal Frame",          "Single-bay portal frame analysis and member sizing.")
        self._reg("structural.frames.braced_frame",          "Structural", "Frames", "Braced Frame",          "Concentrically braced frame lateral resistance check.")
        self._reg("structural.frames.moment_frame",          "Structural", "Frames", "Moment Frame",          "Moment-resisting frame analysis and connection demands.")
        self._reg("structural.trusses.planar_truss",         "Structural", "Trusses", "Planar Truss",          "Method-of-sections truss member force calculation.")
        self._reg("structural.trusses.roof_truss",           "Structural", "Trusses", "Roof Truss",            "Pitched roof truss under gravity and wind loads.")
        self._reg("structural.slabs_plates.flat_plate",      "Structural", "Slabs & Plates", "Flat Plate",     "Flat plate bending capacity and punching shear.")
        self._reg("structural.slabs_plates.stiffened_plate", "Structural", "Slabs & Plates", "Stiffened Plate","Stiffened plate panel effective width and buckling.")
        self._reg("structural.slabs_plates.checkered_plate_capacity", "Structural", "Slabs & Plates", "Checkered Plate Capacity", "Load capacity of chequer/diamond plate flooring.")

        # ── PRESSURE ───────────────────────────────────────────────────────
        self._reg("pressure.vessels.cylindrical_shell",      "Pressure", "Vessels", "Cylindrical Shell",      "Required wall thickness for cylindrical shell per ASME/EN.")
        self._reg("pressure.vessels.spherical_shell",        "Pressure", "Vessels", "Spherical Shell",        "Required wall thickness for spherical shell.")
        self._reg("pressure.vessels.conical_shell",          "Pressure", "Vessels", "Conical Shell",          "Conical shell thickness and junction reinforcement.")
        self._reg("pressure.vessels.ellipsoidal_head",       "Pressure", "Vessels", "Ellipsoidal Head",       "2:1 ellipsoidal head thickness calculation.")
        self._reg("pressure.vessels.hemispherical_head",     "Pressure", "Vessels", "Hemispherical Head",     "Hemispherical head thickness calculation.")
        self._reg("pressure.vessels.flat_head",              "Pressure", "Vessels", "Flat Head",              "Flat cover plate thickness per ASME VIII UG-34.")
        self._reg("pressure.vessels.toriconical_head",       "Pressure", "Vessels", "Toriconical Head",       "Toriconical head thickness with knuckle transition.")
        self._reg("pressure.vessels.nozzle_reinforcement",   "Pressure", "Vessels", "Nozzle Reinforcement",   "Area replacement method for vessel nozzle openings.")
        self._reg("pressure.vessels.vessel_skirt",           "Pressure", "Vessels", "Vessel Skirt",           "Vertical vessel skirt support design under seismic/wind.")
        self._reg("pressure.vessels.saddle_support",         "Pressure", "Vessels", "Saddle Support",         "Horizontal vessel saddle support analysis (Zick method).")
        self._reg("pressure.vessels.leg_support",            "Pressure", "Vessels", "Leg Support",            "Vertical vessel leg support design and anchor bolt sizing.")
        self._reg("pressure.tanks.api650_tank",              "Pressure", "Tanks", "API 650 Tank",             "Atmospheric storage tank design per API 650.")
        self._reg("pressure.tanks.api620_tank",              "Pressure", "Tanks", "API 620 Tank",             "Low-pressure storage tank design per API 620.")
        self._reg("pressure.tanks.tank_shell_course",        "Pressure", "Tanks", "Tank Shell Course",        "Variable design point shell thickness per API 650.")
        self._reg("pressure.tanks.tank_roof",                "Pressure", "Tanks", "Tank Roof",                "Cone/dome roof design and support ring.")
        self._reg("pressure.tanks.tank_bottom",              "Pressure", "Tanks", "Tank Bottom",              "Annular plate and bottom plate thickness.")
        self._reg("pressure.tanks.tank_nozzle",              "Pressure", "Tanks", "Tank Nozzle",              "Tank nozzle reinforcement and orientation.")
        self._reg("pressure.tanks.tank_wind_seismic",        "Pressure", "Tanks", "Tank Wind & Seismic",      "Overturning and sliding checks for tank under wind/seismic.")
        self._reg("pressure.tanks.floating_roof",            "Pressure", "Tanks", "Floating Roof",            "Floating roof pontoon design and stability.")
        self._reg("pressure.piping.pipe_wall_thickness",     "Pressure", "Piping", "Pipe Wall Thickness",     "Minimum wall thickness per ASME B31.3 / B31.1.")
        self._reg("pressure.piping.pipe_span",               "Pressure", "Piping", "Pipe Span",               "Maximum allowable pipe span between supports.")
        self._reg("pressure.piping.pipe_stress_simplified",  "Pressure", "Piping", "Pipe Stress (Simplified)", "Simplified thermal and sustained stress range check.")
        self._reg("pressure.piping.thermal_expansion",       "Pressure", "Piping", "Thermal Expansion",       "Pipe thermal elongation and guided-cantilever analysis.")
        self._reg("pressure.piping.flexibility_analysis",    "Pressure", "Piping", "Flexibility Analysis",    "Pipe loop flexibility and anchor force estimation.")
        self._reg("pressure.piping.pressure_drop",           "Pressure", "Piping", "Pressure Drop",           "Friction and fitting pressure drop (Darcy-Weisbach).")
        self._reg("pressure.piping.water_hammer",            "Pressure", "Piping", "Water Hammer",            "Joukowski water hammer surge pressure calculation.")
        self._reg("pressure.flanges.asme_b16_5_rating",      "Pressure", "Flanges", "ASME B16.5 Rating",      "Flange pressure-temperature rating lookup per ASME B16.5.")
        self._reg("pressure.flanges.flange_bolt_load",       "Pressure", "Flanges", "Flange Bolt Load",       "Required bolt load for seating and operating conditions.")
        self._reg("pressure.flanges.blind_flange",           "Pressure", "Flanges", "Blind Flange",           "Blind flange thickness per ASME VIII App. 2.")
        self._reg("pressure.flanges.weld_neck_flange",       "Pressure", "Flanges", "Weld Neck Flange",       "Weld neck flange hub stress analysis.")
        self._reg("pressure.flanges.slip_on_flange",         "Pressure", "Flanges", "Slip-On Flange",         "Slip-on flange moment capacity and bolt load.")
        self._reg("pressure.flanges.gasket_seating",         "Pressure", "Flanges", "Gasket Seating",         "Gasket seating stress and minimum bolt load calculation.")
        self._reg("pressure.heat_exchangers.shell_and_tube", "Pressure", "Heat Exchangers", "Shell & Tube HX", "TEMA shell-and-tube heat exchanger mechanical design.")
        self._reg("pressure.heat_exchangers.tubesheet_thickness", "Pressure", "Heat Exchangers", "Tubesheet Thickness", "Fixed tubesheet thickness per ASME VIII UHX.")
        self._reg("pressure.heat_exchangers.floating_head",  "Pressure", "Heat Exchangers", "Floating Head HX", "Floating head exchanger design and differential thermal expansion.")
        self._reg("pressure.heat_exchangers.u_tube",         "Pressure", "Heat Exchangers", "U-Tube HX",       "U-tube bundle design and tube-to-tubesheet joint.")

        # ── MECHANICAL ─────────────────────────────────────────────────────
        self._reg("mechanical.bolts.bolt_tension",           "Mechanical", "Bolts", "Bolt Tension",           "Bolt axial tensile capacity and proof load check.")
        self._reg("mechanical.bolts.bolt_shear",             "Mechanical", "Bolts", "Bolt Shear",             "Bolt shear capacity (bearing and slip-critical).")
        self._reg("mechanical.bolts.bolt_combined",          "Mechanical", "Bolts", "Bolt Combined Loading",  "Interaction equation for bolts under tension + shear.")
        self._reg("mechanical.bolts.bolt_group",             "Mechanical", "Bolts", "Bolt Group",             "Bolt group centroid, resultant force, and critical bolt check.")
        self._reg("mechanical.bolts.preload_calculation",    "Mechanical", "Bolts", "Preload Calculation",    "Required preload and elongation from clamping requirement.")
        self._reg("mechanical.bolts.torque_calculation",     "Mechanical", "Bolts", "Torque Calculation",     "Tightening torque from preload (nut factor method).")
        self._reg("mechanical.bolts.thread_stripping",       "Mechanical", "Bolts", "Thread Stripping",       "Minimum thread engagement to prevent stripping failure.")
        self._reg("mechanical.welds.fillet_weld",            "Mechanical", "Welds", "Fillet Weld",            "Fillet weld throat stress and capacity check.")
        self._reg("mechanical.welds.butt_weld",              "Mechanical", "Welds", "Butt Weld",              "Full/partial penetration butt weld capacity.")
        self._reg("mechanical.welds.plug_weld",              "Mechanical", "Welds", "Plug Weld",              "Plug weld shear capacity.")
        self._reg("mechanical.welds.weld_group",             "Mechanical", "Welds", "Weld Group",             "Weld group treated as line – eccentric shear and moment.")
        self._reg("mechanical.welds.weld_throat_check",      "Mechanical", "Welds", "Weld Throat Check",      "Effective throat size verification per AWS/EN.")
        self._reg("mechanical.shafts.shaft_torsion",         "Mechanical", "Shafts", "Shaft Torsion",         "Solid/hollow shaft torsional shear stress and twist angle.")
        self._reg("mechanical.shafts.shaft_bending",         "Mechanical", "Shafts", "Shaft Bending",         "Shaft bending stress and deflection under radial loads.")
        self._reg("mechanical.shafts.shaft_combined_loading","Mechanical", "Shafts", "Shaft Combined Loading", "Von Mises equivalent stress for bending + torsion.")
        self._reg("mechanical.shafts.critical_speed",        "Mechanical", "Shafts", "Critical Speed",        "First critical (whirl) speed by Rayleigh-Ritz method.")
        self._reg("mechanical.shafts.shaft_deflection",      "Mechanical", "Shafts", "Shaft Deflection",      "Shaft deflection check at bearing spans.")
        self._reg("mechanical.springs.helical_compression",  "Mechanical", "Springs", "Helical Compression Spring", "Compression spring rate, stress, and solid height.")
        self._reg("mechanical.springs.helical_extension",    "Mechanical", "Springs", "Helical Extension Spring", "Extension spring rate and hook stress.")
        self._reg("mechanical.springs.torsion_spring",       "Mechanical", "Springs", "Torsion Spring",       "Torsion spring angular rate and stress.")
        self._reg("mechanical.springs.disc_spring",          "Mechanical", "Springs", "Disc Spring (Belleville)", "Belleville washer stiffness and load-deflection curve.")
        self._reg("mechanical.springs.leaf_spring",          "Mechanical", "Springs", "Leaf Spring",          "Semi-elliptic leaf spring rate and stress.")
        self._reg("mechanical.bearings.radial_ball_bearing", "Mechanical", "Bearings", "Radial Ball Bearing",  "Basic dynamic/static capacity and L10 life.")
        self._reg("mechanical.bearings.roller_bearing",      "Mechanical", "Bearings", "Roller Bearing",       "Cylindrical roller bearing load rating and life.")
        self._reg("mechanical.bearings.thrust_bearing",      "Mechanical", "Bearings", "Thrust Bearing",       "Thrust bearing capacity under axial loads.")
        self._reg("mechanical.bearings.bearing_life_l10",    "Mechanical", "Bearings", "Bearing Life (L10)",   "Modified L10 life calculation with application factors.")
        self._reg("mechanical.bearings.dynamic_load_rating", "Mechanical", "Bearings", "Dynamic Load Rating",  "Required dynamic load rating from service loads.")
        self._reg("mechanical.keys_splines.parallel_key",    "Mechanical", "Keys & Splines", "Parallel Key",    "Parallel key shear and bearing stress check.")
        self._reg("mechanical.keys_splines.woodruff_key",    "Mechanical", "Keys & Splines", "Woodruff Key",    "Woodruff key capacity under torque.")
        self._reg("mechanical.keys_splines.spline_capacity", "Mechanical", "Keys & Splines", "Spline Capacity", "Involute spline torque capacity and contact stress.")
        self._reg("mechanical.keys_splines.key_stress_check","Mechanical", "Keys & Splines", "Key Stress Check","Combined stress check for key and keyway.")
        self._reg("mechanical.gears.spur_gear_sizing",       "Mechanical", "Gears", "Spur Gear Sizing",       "Spur gear tooth bending and contact stress (AGMA).")
        self._reg("mechanical.gears.helical_gear_sizing",    "Mechanical", "Gears", "Helical Gear Sizing",    "Helical gear sizing with helix angle corrections.")
        self._reg("mechanical.gears.bevel_gear_sizing",      "Mechanical", "Gears", "Bevel Gear Sizing",      "Straight bevel gear tooth load and stress.")
        self._reg("mechanical.gears.gear_tooth_bending",     "Mechanical", "Gears", "Gear Tooth Bending",     "Lewis bending equation and AGMA Yj factor.")
        self._reg("mechanical.gears.gear_tooth_contact",     "Mechanical", "Gears", "Gear Tooth Contact",     "Hertzian contact (surface) stress for gear teeth.")
        self._reg("mechanical.couplings.rigid_coupling",     "Mechanical", "Couplings", "Rigid Coupling",     "Rigid flange/sleeve coupling torque capacity.")
        self._reg("mechanical.couplings.flexible_coupling",  "Mechanical", "Couplings", "Flexible Coupling",  "Flexible coupling selection and misalignment rating.")
        self._reg("mechanical.couplings.jaw_coupling",       "Mechanical", "Couplings", "Jaw Coupling",       "Jaw/spider coupling torque rating and spider selection.")
        self._reg("mechanical.seals.o_ring_selection",       "Mechanical", "Seals", "O-Ring Selection",       "O-ring groove sizing, compression, and stretch check.")
        self._reg("mechanical.seals.mechanical_seal_check",  "Mechanical", "Seals", "Mechanical Seal Check",  "Mechanical face seal PV factor and flush requirement.")
        self._reg("mechanical.seals.lip_seal",               "Mechanical", "Seals", "Lip Seal",               "Radial lip seal selection and shaft surface finish requirement.")

        # ── LIFTING ────────────────────────────────────────────────────────
        self._reg("lifting.padeyes.padeye_main_plate",       "Lifting", "Padeyes", "Padeye Main Plate",       "Main plate stress checks: pin hole bearing, shear-out, tension.")
        self._reg("lifting.padeyes.padeye_cheek_plate",      "Lifting", "Padeyes", "Padeye Cheek Plate",      "Cheek plate weld and bearing checks.")
        self._reg("lifting.padeyes.padeye_weld",             "Lifting", "Padeyes", "Padeye Weld",             "Weld group connecting padeye to primary structure.")
        self._reg("lifting.padeyes.padeye_pin_check",        "Lifting", "Padeyes", "Padeye Pin Check",        "Lifting pin shear, bending, and bearing stress.")
        self._reg("lifting.padeyes.padeye_full_calc",        "Lifting", "Padeyes", "Padeye Full Calculation", "Complete padeye design calculation per DNV 2.7-1 / EN 12079.")
        self._reg("lifting.slings.wire_rope_sling",          "Lifting", "Slings", "Wire Rope Sling",          "Wire rope sling WLL, angle factor, and utilization.")
        self._reg("lifting.slings.chain_sling",              "Lifting", "Slings", "Chain Sling",              "Chain sling grade 80/100 WLL and angle factor.")
        self._reg("lifting.slings.synthetic_sling",          "Lifting", "Slings", "Synthetic Sling",          "Flat/round synthetic sling WLL and degradation factors.")
        self._reg("lifting.slings.sling_angle_factor",       "Lifting", "Slings", "Sling Angle Factor",       "Sling leg tension as function of included angle.")
        self._reg("lifting.slings.sling_wll",                "Lifting", "Slings", "Sling WLL Check",          "Working load limit check for selected sling configuration.")
        self._reg("lifting.rigging.shackle_selection",       "Lifting", "Rigging", "Shackle Selection",       "Bow/dee shackle WLL selection for given load and angle.")
        self._reg("lifting.rigging.hook_check",              "Lifting", "Rigging", "Hook Check",              "Crane hook WLL verification.")
        self._reg("lifting.rigging.rigging_arrangement",     "Lifting", "Rigging", "Rigging Arrangement",     "Multi-leg rigging COG offset and sling load distribution.")
        self._reg("lifting.rigging.cog_calculation",         "Lifting", "Rigging", "COG Calculation",         "Centre of gravity from mass and geometry data.")
        self._reg("lifting.rigging.lift_point_loads",        "Lifting", "Rigging", "Lift Point Loads",        "Load distribution to each lift point from COG position.")
        self._reg("lifting.spreader_beams.spreader_beam_design","Lifting","Spreader Beams","Spreader Beam Design","Spreader beam bending and compression design.")
        self._reg("lifting.spreader_beams.lifting_beam_design","Lifting","Spreader Beams","Lifting Beam Design", "Lifting beam bending and deflection check.")
        self._reg("lifting.spreader_beams.trunnion_design",  "Lifting", "Spreader Beams", "Trunnion Design",   "Trunnion pin and sleeve design for lifting/skidding.")

        # ── FOUNDATIONS ────────────────────────────────────────────────────
        self._reg("foundations.anchor_bolts.anchor_bolt_tension","Foundations","Anchor Bolts","Anchor Bolt Tension","Cast-in anchor bolt tensile capacity.")
        self._reg("foundations.anchor_bolts.anchor_bolt_shear","Foundations","Anchor Bolts","Anchor Bolt Shear","Anchor bolt shear capacity including friction.")
        self._reg("foundations.anchor_bolts.anchor_bolt_group","Foundations","Anchor Bolts","Anchor Bolt Group","Bolt group under overturning moment and shear.")
        self._reg("foundations.anchor_bolts.anchor_pullout","Foundations","Anchor Bolts","Anchor Pullout",      "Concrete cone breakout capacity (ACI 318 App. D).")
        self._reg("foundations.base_plates.column_base_plate","Foundations","Base Plates","Column Base Plate",  "Wide-flange column base plate design under axial + moment.")
        self._reg("foundations.base_plates.equipment_base_plate","Foundations","Base Plates","Equipment Base Plate","Equipment skid base plate bearing and bending check.")
        self._reg("foundations.base_plates.grout_bearing",   "Foundations","Base Plates","Grout Bearing",       "Non-shrink grout bearing stress verification.")
        self._reg("foundations.base_plates.base_plate_bending","Foundations","Base Plates","Base Plate Bending","Cantilever bending in base plate projection.")
        self._reg("foundations.concrete_bearing.bearing_pressure","Foundations","Concrete Bearing","Bearing Pressure","Contact bearing pressure on concrete pad.")
        self._reg("foundations.concrete_bearing.punching_shear","Foundations","Concrete Bearing","Punching Shear","Punching shear perimeter check around column foot.")
        self._reg("foundations.concrete_bearing.concrete_block_check","Foundations","Concrete Bearing","Concrete Block Check","Unreinforced concrete block capacity under eccentric load.")

        # ── FATIGUE ────────────────────────────────────────────────────────
        self._reg("fatigue.sn_curve.sn_curve_selector",      "Fatigue","S-N Curve","S-N Curve Selector",       "Select applicable S-N curve from standard (IIW/AWS/ASME).")
        self._reg("fatigue.sn_curve.stress_range_calc",      "Fatigue","S-N Curve","Stress Range Calculation",  "Nominal stress range calculation from load history.")
        self._reg("fatigue.sn_curve.damage_accumulation",    "Fatigue","S-N Curve","Damage Accumulation",       "Cumulative fatigue damage from multi-amplitude cycles.")
        self._reg("fatigue.sn_curve.miner_rule",             "Fatigue","S-N Curve","Miner's Rule",              "Palmgren-Miner linear damage summation check.")
        self._reg("fatigue.stress_concentration.kt_factor",  "Fatigue","Stress Concentration","Kt Factor",      "Theoretical stress concentration factor for geometric features.")
        self._reg("fatigue.stress_concentration.notch_factor","Fatigue","Stress Concentration","Notch Factor",  "Fatigue notch factor Kf from Kt and notch sensitivity.")
        self._reg("fatigue.stress_concentration.size_factor","Fatigue","Stress Concentration","Size Factor",     "Size correction factor for fatigue strength.")
        self._reg("fatigue.endurance_limit.modified_goodman","Fatigue","Endurance Limit","Modified Goodman",     "Mean + alternating stress check on Goodman diagram.")
        self._reg("fatigue.endurance_limit.soderberg_check", "Fatigue","Endurance Limit","Soderberg Check",      "Conservative Soderberg fatigue criterion.")
        self._reg("fatigue.endurance_limit.gerber_check",    "Fatigue","Endurance Limit","Gerber Check",         "Gerber parabolic fatigue criterion.")

        # ── THERMAL ────────────────────────────────────────────────────────
        self._reg("thermal.expansion.linear_expansion",      "Thermal","Expansion","Linear Thermal Expansion",  "Free thermal elongation of bar/pipe from ΔT.")
        self._reg("thermal.expansion.pipe_thermal_growth",   "Thermal","Expansion","Pipe Thermal Growth",        "Guided-cantilever estimate for pipe thermal displacement.")
        self._reg("thermal.expansion.expansion_joint_sizing","Thermal","Expansion","Expansion Joint Sizing",     "Axial bellows expansion joint travel and force.")
        self._reg("thermal.expansion.differential_expansion","Thermal","Expansion","Differential Expansion",     "Differential thermal growth between two materials.")
        self._reg("thermal.stress.thermal_stress_bar",       "Thermal","Stress","Thermal Stress – Bar",          "Thermal stress in a constrained bar or rod.")
        self._reg("thermal.stress.thermal_stress_pipe",      "Thermal","Stress","Thermal Stress – Pipe",         "Thermal stress in a constrained pipeline segment.")
        self._reg("thermal.stress.temperature_gradient",     "Thermal","Stress","Temperature Gradient Stress",   "Stress due to through-wall temperature gradient.")
        self._reg("thermal.insulation.heat_loss_pipe",       "Thermal","Insulation","Heat Loss – Pipe",           "Steady-state heat loss from insulated pipe (cylindrical model).")
        self._reg("thermal.insulation.insulation_thickness", "Thermal","Insulation","Insulation Thickness",       "Required insulation thickness from heat flux limit.")
        self._reg("thermal.insulation.cip_coc_method",       "Thermal","Insulation","CIP/COC Method",             "Condensation and surface temperature check for cold insulation.")

        # ── DYNAMICS ───────────────────────────────────────────────────────
        self._reg("dynamics.vibration.natural_frequency_beam","Dynamics","Vibration","Natural Frequency – Beam", "Fundamental natural frequency of beam under various BC.")
        self._reg("dynamics.vibration.natural_frequency_shaft","Dynamics","Vibration","Natural Frequency – Shaft","Shaft lateral natural frequency by Dunkerley.")
        self._reg("dynamics.vibration.sdof_response",        "Dynamics","Vibration","SDOF Dynamic Response",     "Single DOF spring-mass-damper steady-state and transient response.")
        self._reg("dynamics.vibration.resonance_check",      "Dynamics","Vibration","Resonance Check",           "Frequency ratio and dynamic amplification factor check.")
        self._reg("dynamics.rotating_equipment.rotor_balance","Dynamics","Rotating Equipment","Rotor Balancing", "Static and dynamic unbalance calculation.")
        self._reg("dynamics.rotating_equipment.critical_speed_campbell","Dynamics","Rotating Equipment","Campbell Diagram","Speed vs. frequency interference diagram for rotating machinery.")
        self._reg("dynamics.rotating_equipment.bearing_stiffness","Dynamics","Rotating Equipment","Bearing Stiffness","Bearing stiffness and damping coefficient estimation.")

        # ── CIVIL & STRUCTURAL ─────────────────────────────────────────────
        self._reg("civil_structural.retaining_walls.gravity_wall","Civil & Structural","Retaining Walls","Gravity Wall","Gravity retaining wall overturning, sliding, and bearing check.")
        self._reg("civil_structural.retaining_walls.cantilever_wall","Civil & Structural","Retaining Walls","Cantilever Wall","RC cantilever retaining wall stem and footing design.")
        self._reg("civil_structural.stairs_ladders.steel_staircase","Civil & Structural","Stairs & Ladders","Steel Staircase","Industrial steel staircase stringer and tread design.")
        self._reg("civil_structural.stairs_ladders.cage_ladder","Civil & Structural","Stairs & Ladders","Cage Ladder","Fixed cage ladder rung and stringer capacity per EN/OSHA.")
        self._reg("civil_structural.stairs_ladders.ship_staircase","Civil & Structural","Stairs & Ladders","Ship Staircase","Ship staircase inclination and load checks.")
        self._reg("civil_structural.handrails_guardrails.handrail_post","Civil & Structural","Handrails","Handrail Post","Handrail post base weld and bending under horizontal load.")
        self._reg("civil_structural.handrails_guardrails.handrail_top_rail","Civil & Structural","Handrails","Top Rail","Top rail bending span check under crowd load.")

        # ── MISCELLANEOUS ──────────────────────────────────────────────────
        self._reg("miscellaneous.pressure_relief.prv_sizing","Miscellaneous","Pressure Relief","PRV Sizing",     "Pressure relief valve orifice area sizing (API 520/526).")
        self._reg("miscellaneous.pressure_relief.rupture_disk_sizing","Miscellaneous","Pressure Relief","Rupture Disk Sizing","Rupture disk bore sizing for vapor/liquid relief.")
        self._reg("miscellaneous.pressure_relief.relief_load_calc","Miscellaneous","Pressure Relief","Relief Load Calculation","Fire case and blocked outlet relief load estimation.")
        self._reg("miscellaneous.skids_frames.equipment_skid","Miscellaneous","Skids & Frames","Equipment Skid", "Skid frame beam sizing and deflection under equipment loads.")
        self._reg("miscellaneous.skids_frames.skid_beam_sizing","Miscellaneous","Skids & Frames","Skid Beam Sizing","Longitudinal and cross-beam sizing for process skid.")
        self._reg("miscellaneous.skids_frames.forklift_pocket","Miscellaneous","Skids & Frames","Forklift Pocket","Forklift pocket tube wall and bearing check.")
        self._reg("miscellaneous.containers_enclosures.workshop_container","Miscellaneous","Containers","Workshop Container","20/40 ft container modification structural check.")
        self._reg("miscellaneous.containers_enclosures.equipment_housing","Miscellaneous","Containers","Equipment Housing","Custom equipment enclosure frame and cladding design.")


# Module-level singleton instance used throughout the application
registry = ModuleRegistry()
