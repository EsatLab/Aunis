"""Composite commands implemented by Aunis itself."""
from __future__ import annotations
import time
from operator import index
import numpy as np
from scipy.optimize import curve_fit

class Procedures:
    """Reusable higher-level procedures built from raw Nanonis commands."""
    def __init__(self, engine): 
        self.engine = engine

    @property
    def nanonis(self): 
        return self.engine.connection.device

    @staticmethod
    def _scan_reply(reply):
        # A failed read must never be followed by a write using stale values.
        error, response, values = reply
        if error and (not isinstance(error, (list, tuple)) or any(map(str, error))):
            raise RuntimeError(error)
        return response, values

    def _scan_frame(self):
        response, values = self._scan_reply(self.nanonis.Scan_FrameGet())
        x, y, width, height, angle = map(float, values)
        if not np.isfinite([x, y, width, height, angle]).all() or width <= 0 or height <= 0:
            raise ValueError("Invalid scan frame returned by Nanonis")
        return response, (x, y, width, height, angle)

    def _set_scan_frame(self, x, y, width, height, angle):
        frame = np.asarray([x, y, width, height, angle], dtype=np.float32)
        if not np.isfinite(frame).all() or frame[2] <= 0 or frame[3] <= 0:
            raise ValueError("Invalid scan frame")
        response, _ = self._scan_reply(self.nanonis.Scan_FrameSet(*frame))
        return "", response, []

    def scan_position_get(self):
        response, frame = self._scan_frame()
        return "", response, frame[:2]

    def scan_position_set(self, x, y):
        _, frame = self._scan_frame()
        return self._set_scan_frame(x, y, *frame[2:])

    def scan_position_add(self, dx, dy):
        _, (x, y, width, height, angle) = self._scan_frame()
        target = (float(np.float32(x + dx)), float(np.float32(y + dy)))
        _, response, _ = self._set_scan_frame(*target, width, height, angle)
        return "", response, target

    def scan_size_get(self):
        response, frame = self._scan_frame()
        return "", response, frame[2:4]

    def scan_size_set(self, width, height):
        _, (x, y, _, _, angle) = self._scan_frame()
        return self._set_scan_frame(x, y, width, height, angle)

    def scan_angle_get(self):
        response, frame = self._scan_frame()
        return "", response, [frame[4]]

    def scan_angle_set(self, angle):
        _, frame = self._scan_frame()
        return self._set_scan_frame(*frame[:4], angle)

    def scan_pixels_get(self):
        response, (_, _, pixels, lines) = self._scan_reply(self.nanonis.Scan_BufferGet())
        return "", response, [int(pixels), int(lines)]

    def scan_pixels_set(self, pixels, lines):
        if pixels <= 0 or lines <= 0:
            raise ValueError("Pixels and lines must be positive")
        _, (count, channels, _, _) = self._scan_reply(self.nanonis.Scan_BufferGet())
        # nanonis_spm can decode each channel as a one-element tuple.
        # BufferSet needs a mutable flat list and supplies its own count.
        ids = np.asarray(channels)
        if ids.shape not in ((count,), (count, 1)):
            raise ValueError("Inconsistent scan channel list")
        indexes = [index(channel) for channel in ids.flat]
        response, _ = self._scan_reply(self.nanonis.Scan_BufferSet(indexes, pixels, lines))
        return "", response, []

    def get_xy(self):
        e,r,v=self.nanonis.FolMe_XYPosGet(1); 
        return e,r,[v[0],v[1]]
    
    def get_z(self):
        e,r,v=self.nanonis.ZCtrl_ZPosGet(); 
        return e,r,[v[0]]
    
    def set_xy(self,x,y): 
        return self.nanonis.FolMe_XYPosSet(np.float64(x),np.float64(y),1)

    def set_z(self,z): 
        return self.nanonis.ZCtrl_ZPosSet(np.float32(z))

    def add_x(self,dx):
        _,_,(x,y)=self.get_xy(); self.set_xy(x+dx,y); 
        return "","",[x+dx,y]
    
    def add_y(self,dy):
        _,_,(x,y)=self.get_xy(); self.set_xy(x,y+dy); 
        return "","",[x,y+dy]
    
    def add_z(self,dz):
        _,_,(z,)=self.get_z(); self.set_z(z+dz); 
        return "","",[z+dz]
    
    def add_bias(self,dv):
        _,_,v=self.nanonis.Bias_Get(); value=v[0]+dv; e,r,out=self.nanonis.Bias_Set(np.float32(value)); 
        return e,r,[value] if not out else out
    
    def add_current(self,di):
        _,_,v=self.nanonis.ZCtrl_SetpntGet(); value=v[0]+di; e,r,out=self.nanonis.ZCtrl_SetpntSet(np.float32(value)); 
        return e,r,[value] if not out else out

    def wait(self,duration): 
        time.sleep(float(duration)); 
        return "","",[]

    def correct_z_drift(self,duration):
        state=self.engine.call("drift.Get").values
        enabled,vx,vy,vz=state[:4]

        dt=1.0; count=max(2,int(float(duration)/dt)); t=np.arange(count)*dt; z=np.empty(count)

        for i in range(count): 
            z[i]=self.get_z()[2][0]; 
            time.sleep(dt)

        slope=curve_fit(lambda x,m,b:x*m+b,t,z)[0][0]        
        new_vz=vz+slope if enabled else slope

        return self.nanonis.Piezo_DriftCompSet(np.uint32(1),np.float32(vx if enabled else 0),np.float32(vy if enabled else 0),np.float32(new_vz),np.float32(10.0))

    def atom_pick_up(self,setpoint_current,setpoint_bias,delay,pulse,approach):
        _,_,current=self.nanonis.ZCtrl_SetpntGet(); _,_,bias=self.nanonis.Bias_Get()
        props=self.nanonis.TipShaper_PropsGet()[2]

        self.nanonis.Bias_Set(np.float32(setpoint_bias)); self.nanonis.ZCtrl_SetpntSet(np.float32(setpoint_current)); time.sleep(float(delay))
        self.nanonis.TipShaper_PropsSet(props[0],False,props[2],approach,0.2,pulse,0.1,-approach,0.2,props[9],1)
        self.nanonis.TipShaper_Start(1,-1)
        self.nanonis.TipShaper_PropsSet(*props)
        
        time.sleep(float(delay)); self.nanonis.Bias_Set(np.float32(bias[0])); self.nanonis.ZCtrl_SetpntSet(np.float32(current[0])); time.sleep(float(delay))
        return "","",[]


__all__ = ['Procedures']
