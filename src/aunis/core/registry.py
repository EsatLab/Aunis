"""Central command registry. This is the single source of truth for both frontends."""
import numpy as np
import nanonis_spm
from .models import ArgumentSpec, CommandSpec
from .procedures import Procedures

FUNCTION_REGISTRY = {
    "bias.Set": {
        "func": nanonis_spm.Nanonis.Bias_Set,
        "args": {
            "Bias value (V)": {"type": np.float32, "default": 0.5, "user": True}
        },
    },
    "bias.Get": {
        "func": nanonis_spm.Nanonis.Bias_Get,
        "args": {
        },
    },
    "current.Set": {
        "func": nanonis_spm.Nanonis.ZCtrl_SetpntSet,
        "args": {
            "Z-Controller setpoint": {"type": np.float32, "default": 100e-12, "user": True},
        },
    },
    "current.Get": {
        "func": nanonis_spm.Nanonis.ZCtrl_SetpntGet,
        "args": {          
        },
    },
    "fb.Set": {
        "func": nanonis_spm.Nanonis.ZCtrl_OnOffSet,
        "args": {
            "Z-Controller status": {"type": np.uint32, "default": 1, "user": True},
        },
    },
    "fb.Get": {
        "func": nanonis_spm.Nanonis.ZCtrl_OnOffGet,
        "args": {
        },
    },
    "biasSpec.Start": {
        "func": nanonis_spm.Nanonis.BiasSpectr_Start,
        "args": {
            "Get data": {"type": np.uint32, "default": 0, "user": False},
            "Save base name": {"type": str, "default": "", "user": False},
        },
    },
    "biasSpec.LimitsGet": {
        "func": nanonis_spm.Nanonis.BiasSpectr_LimitsGet,
        "args": {
        },
    },
    "biasSpec.LimitsSet": {
        "func": nanonis_spm.Nanonis.BiasSpectr_LimitsSet,
        "args": {
            "Start value (V)": {"type": np.float32, "default": 0.1, "user": True},
            "End value (V)": {"type": np.float32, "default": 1.0, "user": True},
        },
    },
    "biasSpec.SweepsSet": {
        "func": nanonis_spm.Nanonis.BiasSpectr_PropsSet,
        "args": {
            "Save all": {"type": np.uint16, "default": 1, "user": False},
            "Number of sweeps": {"type": np.int32, "default": 0, "user": True},
            "Backward sweeps": {"type": np.uint16, "default": 0, "user": False},
            "Number of points": {"type": np.int32, "default": 0, "user": False},
            "Z offset (m)": {"type": np.float32, "default": 0, "user": False},
            "Autosave": {"type": np.uint16, "default": 0, "user": False},
            "Show save dialog": {"type": np.uint16, "default": 0, "user": False}
        },
    },
    "biasSpec.PointsSet": {
        "func": nanonis_spm.Nanonis.BiasSpectr_PropsSet,
        "args": {
            "Save all": {"type": np.uint16, "default": 1, "user": False},
            "Number of sweeps": {"type": np.int32, "default": 0, "user": False},
            "Backward sweeps": {"type": np.uint16, "default": 0, "user": False},
            "Number of points": {"type": np.int32, "default": 0, "user": True},
            "Z offset (m)": {"type": np.float32, "default": 0, "user": False},
            "Autosave": {"type": np.uint16, "default": 0, "user": False},
            "Show save dialog": {"type": np.uint16, "default": 0, "user": False}
        },
    },
    "scan.Start": {
        "func": nanonis_spm.Nanonis.Scan_Action,
        "args": {
            "Scan action": {"type": np.uint16, "default": 0, "user": False},
            "Scan direction": {"type": np.uint32, "default": 0, "user": False},
        },
    },
    "scan.Wait": {
        "func": nanonis_spm.Nanonis.Scan_WaitEndOfScan,
        "args": {
            "Timeout (ms)": {"type": np.int32, "default": -1, "user": False},
        },
    },
    "scan.PositionGet": {
        "func": Procedures.scan_position_get,
        "args": {},
    },
    "scan.PositionSet": {
        "func": Procedures.scan_position_set,
        "args": {
            "Center X (m)": {"type": np.float32, "default": None, "user": True},
            "Center Y (m)": {"type": np.float32, "default": None, "user": True},
        },
    },
    "scan.PositionAdd": {
        "func": Procedures.scan_position_add,
        "args": {
            "X displacement (m)": {"type": np.float32, "default": None, "user": True},
            "Y displacement (m)": {"type": np.float32, "default": None, "user": True},
        },
    },
    "scan.SizeGet": {
        "func": Procedures.scan_size_get,
        "args": {},
    },
    "scan.SizeSet": {
        "func": Procedures.scan_size_set,
        "args": {
            "Width (m)": {"type": np.float32, "default": None, "user": True},
            "Height (m)": {"type": np.float32, "default": None, "user": True},
        },
    },
    "scan.AngleGet": {
        "func": Procedures.scan_angle_get,
        "args": {},
    },
    "scan.AngleSet": {
        "func": Procedures.scan_angle_set,
        "args": {
            "Angle (deg)": {"type": np.float32, "default": None, "user": True},
        },
    },
    "scan.PixelsGet": {
        "func": Procedures.scan_pixels_get,
        "args": {},
    },
    "scan.PixelsSet": {
        "func": Procedures.scan_pixels_set,
        "args": {
            "Pixels per line": {"type": np.int32, "default": None, "user": True},
            "Scan lines": {"type": np.int32, "default": None, "user": True},
        },
    },
    "lockin.PhaseSet": {
        "func": nanonis_spm.Nanonis.LockIn_DemodPhasSet,
        "args": {
            "Demodulator number": {"type": np.int32, "default": 1, "user": False},
            "Phase (deg)": {"type": np.float32, "default": 0.0, "user": True},
        },
    },
    "lockin.PhaseGet": {
        "func": nanonis_spm.Nanonis.LockIn_DemodPhasGet,
        "args": {
            "Demodulator number": {"type": np.int32, "default": 1, "user": False},        
        },
    },
    "lockin.AmplSet": {
        "func": nanonis_spm.Nanonis.LockIn_ModAmpSet,
        "args": {
            "Modulator number": {"type": np.int32, "default": 1, "user": False},
            "Amplitude": {"type": np.float32, "default": 1e-3, "user": True},
        },
    },
    "lockin.AmplGet": {
        "func": nanonis_spm.Nanonis.LockIn_ModAmpGet,
        "args": {
            "Modulator number": {"type": np.int32, "default": 1, "user": False}, 
        },
    },
    "lockin.FreqSet": {
        "func": nanonis_spm.Nanonis.LockIn_ModPhasFreqSet,
        "args": {
            "Modulator number": {"type": np.int32, "default": 1, "user": False},
            "Frequency (Hz)": {"type": np.float32, "default": 187.0, "user": True},
        },
    },
    "lockin.FreqGet": {
        "func": nanonis_spm.Nanonis.LockIn_ModPhasFreqGet,
        "args": {
            "Modulator number": {"type": np.int32, "default": 1, "user": False}, 
        },
    },
    "lockin.ModSet": {
        "func": nanonis_spm.Nanonis.LockIn_ModOnOffSet,
        "args": {
            "Modulator number": {"type": np.int32, "default": 1, "user": False},
            "Lock-In On/Off": {"type": np.uint32, "default": 1, "user": True},
        },
    },
    "atomtrack.ModSet": {
        "func": nanonis_spm.Nanonis.AtomTrack_CtrlSet,
        "args": {
            "AT control": {"type": np.uint16, "default": 0, "user": False},
            "Status": {"type": np.uint16, "default": 0, "user": True},
        },
    },
    "atomtrack.CtrlSet": {
        "func": nanonis_spm.Nanonis.AtomTrack_CtrlSet,
        "args": {
             "AT control": {"type": np.uint16, "default": 1, "user": False},
            "Status": {"type": np.uint16, "default": 0, "user": True},
        },
    },
    "atomtrack.DriftMeasSet": {
        "func": nanonis_spm.Nanonis.AtomTrack_CtrlSet,
        "args": {
             "AT control": {"type": np.uint16, "default": 2, "user": False},
            "Status": {"type": np.uint16, "default": 0, "user": True},
        },
    },
    "atomtrack.DriftComp": {
        "func": nanonis_spm.Nanonis.AtomTrack_DriftComp,
        "args": {
        },
    },
    "withdraw": {
        "func": nanonis_spm.Nanonis.ZCtrl_Withdraw,
        "args": {
            "Wait until finished": {"type": np.uint32, "default": 1, "user": False},
            "punTimeout (ms)ct": {"type": np.int32, "default": -1, "user": False},
        },
    },
    "drift.Get": {
        "func": nanonis_spm.Nanonis.Piezo_DriftCompGet,
        "args": {
        },
    },
    "drift.Set": {
        "func": nanonis_spm.Nanonis.Piezo_DriftCompSet,
        "args": {
            "Compensation status": {"type": np.uint32, "default": 1, "user": True},
            "Vx (m/s)": {"type": np.float32, "default": 0.0, "user": True},
            "Vy (m/s)": {"type": np.float32, "default": 0.0, "user": True},
            "Vz (m/s)": {"type": np.float32, "default": 0.0, "user": True},
            "Saturation limit (%)": {"type": np.float32, "default": 10.0, "user": False},
        },
    },
    "xy.Get": {
        "func": Procedures.get_xy,
        "args": {
        },
    },
    "xy.Set": {
        "func": Procedures.set_xy,
        "args": {
            "x (m)": {"type": np.float64, "default": 0.0, "user": True},
            "y (m)": {"type": np.float64, "default": 0.0, "user": True},
        },
    },
    "z.Get": {
        "func": Procedures.get_z,
        "args": {
        },
    },
    "z.Set": {
        "func": Procedures.set_z,
        "args": {
            "z (m)": {"type": np.float32, "default": 0.0, "user": True},
        },
    },
    "x.Add": {
        "func": Procedures.add_x,
        "args": {
            "dx (m)": {"type": np.float64, "default": 0.0, "user": True},
        },
    },
    "y.Add": {
        "func": Procedures.add_y,
        "args": {
            "dy (m)": {"type": np.float64, "default": 0.0, "user": True},
        },
    },
    "z.Add": {
        "func": Procedures.add_z,
        "args": {
            "dz (m)": {"type": np.float32, "default": 0.0, "user": True},
        },
    },
    "wait": {
        "func": Procedures.wait,
        "args": {
            "Time (s)": {"type": np.uint32, "default": 5, "user": True},
        },
    },
    "bias.Add": {
        "func": Procedures.add_bias,
        "args": {
            "Bias value (V)": {"type": np.float32, "default": 0.1, "user": True},
        },
    },
    "current.Add": {
        "func": Procedures.add_current,
        "args": {
            "Current value (A)": {"type": np.float32, "default": 50e-12, "user": True},
        },
    },
    "drift.correctZ": {
        "func": Procedures.correct_z_drift,
        "args": {
            "Time (s)": {"type": np.uint32, "default": 5, "user": True},
        },
    },

}

def _target_for(function):
    owner=getattr(function,"__qualname__","").split(".",1)[0]
    if owner == "Nanonis": return "nanonis"
    if owner == "Procedures": return "procedures"
    return "function"

def build_registry():
    registry={}
    for name,data in FUNCTION_REGISTRY.items():
        arguments=tuple(ArgumentSpec(arg_name,info["type"],info["user"],info["default"]) for arg_name,info in data["args"].items())
        registry[name]=CommandSpec(name,data["func"],arguments,_target_for(data["func"]))
    return registry

COMMANDS=build_registry()


__all__ = ['COMMANDS', 'FUNCTION_REGISTRY', 'build_registry']
