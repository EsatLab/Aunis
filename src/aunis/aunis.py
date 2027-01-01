"""Python API for Aunis."""

from __future__ import annotations

from typing import Any

from .core.commands import CommandExecutor
from .core.models import CommandCall, CommandResult


class _Namespace:
    """Base class for typed command namespaces."""

    def __init__(self, client: "Aunis") -> None:
        self._client = client

    def _call(self, command: str, *args: Any) -> CommandResult:
        return self._client.call(command, *args)

    def _value(self, command: str, *args: Any) -> Any:
        return self._call(command, *args).value


class BiasNamespace(_Namespace):
    """
    Provides access to the sample bias voltage applied across the tunneling
    junction.

    The bias voltage is specified in volts (V).
    """

    def set(self, value: float) -> None:
        """
        Set the sample bias in volts.

        Parameters
        ----------
        value : float
            Absolute setpoint in V.

        Notes
        -----
        Scripting command: ``bias.Set``.
        """
        self._call("bias.Set", value)

    def get(self) -> float:
        """
        Return the sample bias in volts.

        Returns
        -------
        float
            Bias in V.

        Notes
        -----
        Scripting command: ``bias.Get``.
        """
        return float(self._value("bias.Get"))

    def add(self, value: float) -> float:
        """
        Read the sample bias, add *value* and apply the result.

        At 100 mV, ``aunis.bias.add(0.05)`` sets the bias to 150 mV.

        Parameters
        ----------
        value : float
            Change in volts. A negative value decreases the sample bias.

        Returns
        -------
        float
            Updated bias in V.

        Notes
        -----
        Scripting command: ``bias.Add``.
        """
        return float(self._value("bias.Add", value))


class CurrentNamespace(_Namespace):
    """
    Provides access to the tunneling current setpoint of the Z-controller.

    The current setpoint is specified in amperes (A).
    """

    def set(self, value: float) -> None:
        """
        Set the tunnelling-current setpoint in amperes.

        Parameters
        ----------
        value : float
            Absolute setpoint in A.

        Notes
        -----
        Scripting command: ``current.Set``.
        """
        self._call("current.Set", value)

    def get(self) -> float:
        """
        Return the current setpoint in amperes.

        Returns
        -------
        float
            Current setpoint in A.

        Notes
        -----
        Scripting command: ``current.Get``.
        """
        return float(self._value("current.Get"))

    def add(self, value: float) -> float:
        """
        Read the tunnelling current setpoint, add *value* and apply the result.

        At 50 pA, ``aunis.current.add(-10e-12)`` sets the current setpoint to 40 pA.

        Parameters
        ----------
        value : float
            Change in amperes. A negative value decreases the tunnelling current setpoint.

        Returns
        -------
        float
            Updated current setpoint in A.

        Notes
        -----
        Scripting command: ``current.Add``.
        """
        return float(self._value("current.Add", value))


class FeedbackNamespace(_Namespace):
    """
    Provides access to the feedback loop of the Z-controller.

    The feedback loop regulates the vertical tip position to maintain the tunneling
    current at the specified setpoint.
    """

    def set(self, enabled: bool | int) -> None:
        """
        Enable or disable the Z controller.

        Parameters
        ----------
        enabled : bool | int
            Use 1 to enable or 0 to disable.

        Notes
        -----
        Scripting command: ``fb.Set``.
        """
        self._call("fb.Set", int(enabled))

    def get(self) -> bool:
        """
        Return whether the Z controller is enabled.

        Returns
        -------
        bool
            True when feedback is enabled.

        Notes
        -----
        Scripting command: ``fb.Get``.
        """
        return bool(self._value("fb.Get"))


class ScanNamespace(_Namespace):
    """
    Provides access to scan frame settings and image acquisition in Nanonis.

    The frame center, width and height are specified in metres. The angle is
    specified in degrees. Pixel counts define the sampling of the scan area.
    The frame center is distinct from the current STM tip position.
    """

    def position_get(self) -> tuple[float, float]:
        """
        Read the scan frame center in metres.

        Returns
        -------
        tuple[float, float]
            Current center coordinates (X, Y) in metres.

        Notes
        -----
        Scripting command: ``scan.PositionGet``.
        """
        return self._value("scan.PositionGet")

    def position_set(self, x: float, y: float) -> None:
        """
        Set the absolute position of the scan frame center.

        Parameters
        ----------
        x : float
            Absolute X coordinate of the frame center in metres.
        y : float
            Absolute Y coordinate of the frame center in metres.

        Notes
        -----
        Scripting command: ``scan.PositionSet``.
        The width, height and angle are preserved.
        """
        self._call("scan.PositionSet", x, y)

    def position_add(self, dx: float, dy: float) -> tuple[float, float]:
        """
        Shift the scan frame center relative to its current position.

        Parameters
        ----------
        dx : float
            Signed change in the X coordinate in metres.
        dy : float
            Signed change in the Y coordinate in metres.

        Returns
        -------
        tuple[float, float]
            Target center (X + dx, Y + dy) in metres. Use position_get() for
            readback.

        Notes
        -----
        Scripting command: ``scan.PositionAdd``.
        Offsets are applied along X and Y, independently of the scan angle.
        """
        return self._value("scan.PositionAdd", dx, dy)

    def size_get(self) -> tuple[float, float]:
        """
        Read the physical dimensions of the scan frame.

        Returns
        -------
        tuple[float, float]
            Width and height in metres, in that order.

        Notes
        -----
        Scripting command: ``scan.SizeGet``.
        """
        return self._value("scan.SizeGet")

    def size_set(self, width: float, height: float) -> None:
        """
        Set the width and height of the scan frame in metres.

        Parameters
        ----------
        width : float
            Positive frame width in metres.
        height : float
            Positive frame height in metres.

        Notes
        -----
        Scripting command: ``scan.SizeSet``.
        The center and angle are preserved.
        """
        self._call("scan.SizeSet", width, height)

    def angle_get(self) -> float:
        """
        Read the orientation of the scan frame.

        Returns
        -------
        float
            Frame angle in degrees. Positive angles are clockwise.

        Notes
        -----
        Scripting command: ``scan.AngleGet``.
        """
        return self._value("scan.AngleGet")

    def angle_set(self, angle: float) -> None:
        """
        Set the absolute rotation angle of the scan frame.

        Parameters
        ----------
        angle : float
            Absolute frame angle in degrees. Positive angles are clockwise.

        Notes
        -----
        Scripting command: ``scan.AngleSet``.
        The center and dimensions are preserved.
        """
        self._call("scan.AngleSet", angle)

    def pixels_get(self) -> tuple[int, int]:
        """
        Read the scan resolution.

        Returns
        -------
        tuple[int, int]
            Pixels per line and number of scan lines, in that order.

        Notes
        -----
        Scripting command: ``scan.PixelsGet``.
        """
        return self._value("scan.PixelsGet")

    def pixels_set(self, pixels: int, lines: int) -> None:
        """
        Set the pixels per line and number of scan lines.

        Parameters
        ----------
        pixels : int
            Positive number of pixels per scan line.
        lines : int
            Positive number of scan lines.

        Notes
        -----
        Scripting command: ``scan.PixelsSet``.
        Recorded channels are preserved. Nanonis rounds pixels per line to a multiple
        of 16. Use pixels_get() to read back the applied resolution.
        """
        self._call("scan.PixelsSet", pixels, lines)

    def start(self) -> None:
        """
        Start a scan using the registry defaults.

        Notes
        -----
        Scripting command: ``scan.Start``. Use scan.wait() to wait for completion.
        """
        self._call("scan.Start")

    def wait(self) -> None:
        """
        Wait until the current scan has finished.

        Notes
        -----
        Scripting command: ``scan.Wait``.
        """
        self._call("scan.Wait")


class XYNamespace(_Namespace):
    """
    Provides access to the lateral position of the STM tip.

    The tip position is specified by its X and Y coordinates in metres (m).
    """

    def get(self) -> tuple[float, float]:
        """
        Return the current lateral tip position in metres.

        Returns
        -------
        tuple[float, float]
            Lateral tip coordinates (X, Y) in metres.

        Notes
        -----
        Scripting command: ``xy.Get``.
        """
        values = self._value("xy.Get")
        return float(values[0]), float(values[1])

    def set(self, x: float, y: float) -> None:
        """
        Move the tip to absolute X and Y coordinates in metres.

        Parameters
        ----------
        x : float
            Absolute X coordinate of the tip in metres.
        y : float
            Absolute Y coordinate of the tip in metres.

        Notes
        -----
        Scripting command: ``xy.Set``.
        """
        self._call("xy.Set", x, y)


class XNamespace(_Namespace):
    """
    Provides functionality for relative displacement of the STM tip along the
    X-axis.

    Displacements are specified in metres (m).
    """

    def add(self, value: float) -> tuple[float, float]:
        """
        Add *value* to the current X coordinate of the tip. Keep Y unchanged.

        Parameters
        ----------
        value : float
            Displacement in metres. A negative value decreases X.

        Returns
        -------
        tuple[float, float]
            Target pair ``(x + value, y)`` in metres.

        Notes
        -----
        Scripting command: ``x.Add``.
        Use ``aunis.xy.get()`` for a separate position readback.
        """
        values = self._value("x.Add", value)
        return float(values[0]), float(values[1])


class YNamespace(_Namespace):
    """
    Provides functionality for relative displacement of the STM tip along the
    Y-axis.

    Displacements are specified in metres (m).
    """

    def add(self, value: float) -> tuple[float, float]:
        """
        Add *value* to the current Y coordinate of the tip. Keep X unchanged.

        Parameters
        ----------
        value : float
            Displacement in metres. A negative value decreases Y.

        Returns
        -------
        tuple[float, float]
            Target pair ``(x, y + value)`` in metres.

        Notes
        -----
        Scripting command: ``y.Add``.
        Use ``aunis.xy.get()`` for a separate position readback.
        """
        values = self._value("y.Add", value)
        return float(values[0]), float(values[1])


class ZNamespace(_Namespace):
    """
    Provides access to the vertical position of the STM tip.

    Both absolute positioning and relative displacements are supported. Positions
    and displacements are specified in metres (m).
    """

    def get(self) -> float:
        """
        Return the current vertical tip position in metres.

        Returns
        -------
        float
            Z coordinate of the tip in metres.

        Notes
        -----
        Scripting command: ``z.Get``.
        """
        return float(self._value("z.Get"))

    def set(self, value: float) -> None:
        """
        Move the tip to an absolute Z coordinate in metres.

        Parameters
        ----------
        value : float
            Target Z coordinate of the tip in metres.

        Notes
        -----
        Scripting command: ``z.Set``. Switch feedback off before direct Z motion.
        """
        self._call("z.Set", value)

    def add(self, value: float) -> float:
        """
        Add *value* to the current Z coordinate of the tip.

        Parameters
        ----------
        value : float
            Displacement in metres. A negative value decreases Z.

        Returns
        -------
        float
            Target coordinate ``z + value`` in metres.

        Notes
        -----
        Scripting command: ``z.Add``.
        Use ``aunis.z.get()`` for a separate position readback. Switch feedback off before direct Z motion.
        """
        return float(self._value("z.Add", value))


class BiasSpecNamespace(_Namespace):
    """
    Provides access to the Nanonis Bias Spectroscopy module for configuring and
    acquiring bias-dependent tunneling spectra.
    """

    def start(self) -> None:
        """
        Performs bias spectroscopy.

        Notes
        -----
        Scripting command: ``biasSpec.Start``.
        """
        self._call("biasSpec.Start")

    def limits_get(self) -> Any:
        """
        Returns the start and end values for bias spectroscopy.

        Returns
        -------
        Any
            Start and end voltages in V.

        Notes
        -----
        Scripting command: ``biasSpec.LimitsGet``.
        """
        return self._value("biasSpec.LimitsGet")

    def limits_set(self, start: float, end: float) -> None:
        """
        Sets the start and end values for bias spectroscopy to start and end respectively.

        Parameters
        ----------
        start : float
            Start bias in V.
        end : float
            End bias in V.

        Notes
        -----
        Scripting command: ``biasSpec.LimitsSet``.
        """
        self._call("biasSpec.LimitsSet", start, end)

    def sweeps_set(self, sweeps: int) -> None:
        """
        Sets the number of sweeps for bias spectroscopy to number.

        Parameters
        ----------
        sweeps : int
            Number of sweeps.

        Notes
        -----
        Scripting command: ``biasSpec.SweepsSet``.
        """
        self._call("biasSpec.SweepsSet", sweeps)

    def points_set(self, points: int) -> None:
        """
        Sets the number of points for bias spectroscopy to number.

        Parameters
        ----------
        points : int
            Number of data points.

        Notes
        -----
        Scripting command: ``biasSpec.PointsSet``.
        """
        self._call("biasSpec.PointsSet", points)


class LockInNamespace(_Namespace):
    """
    Provides access to the Nanonis Lock-In module.

    Available settings include modulation frequency, amplitude and status, as well
    as the demodulator phase.
    """

    def phase_set(self, phase: float) -> None:
        """
        Sets the phase of the Lock-In (demod. number 1) to phase.

        Parameters
        ----------
        phase : float
            Phase in degrees.

        Notes
        -----
        Scripting command: ``lockin.PhaseSet``.
        """
        self._call("lockin.PhaseSet", phase)

    def phase_get(self) -> float:
        """
        Returns the phase of the Lock-In (demod. number 1).

        Returns
        -------
        float
            Lock-in phase in degrees.

        Notes
        -----
        Scripting command: ``lockin.PhaseGet``.
        """
        return float(self._value("lockin.PhaseGet"))

    def ampl_set(self, amplitude: float) -> None:
        """
        Sets the amplitude of the Lock-In (demod. number 1) to amplitude.

        Parameters
        ----------
        amplitude : float
            Modulation amplitude in V.

        Notes
        -----
        Scripting command: ``lockin.AmplSet``.
        """
        self._call("lockin.AmplSet", amplitude)

    def ampl_get(self) -> float:
        """
        Returns the amplitude of the Lock-In (demod. number 1).

        Returns
        -------
        float
            Modulation amplitude in V.

        Notes
        -----
        Scripting command: ``lockin.AmplGet``.
        """
        return float(self._value("lockin.AmplGet"))

    def freq_set(self, frequency: float) -> None:
        """
        Sets the frequency of the Lock-In (demod. number 1) to frequency.

        Parameters
        ----------
        frequency : float
            Frequency in Hz.

        Notes
        -----
        Scripting command: ``lockin.FreqSet``.
        """
        self._call("lockin.FreqSet", frequency)

    def freq_get(self) -> float:
        """
        Returns the frequency of the Lock-In (demod. number 1).

        Returns
        -------
        float
            Modulation frequency in Hz.

        Notes
        -----
        Scripting command: ``lockin.FreqGet``.
        """
        return float(self._value("lockin.FreqGet"))

    def mod_set(self, enabled: bool | int) -> None:
        """
        Sets the status of the Lock-In (demod. number 1) modulation to status.

        Parameters
        ----------
        enabled : bool | int
            Use 1 to enable or 0 to disable.

        Notes
        -----
        Scripting command: ``lockin.ModSet``.
        """
        self._call("lockin.ModSet", int(enabled))


class AtomTrackNamespace(_Namespace):
    """
    Provides access to the Nanonis Atom Tracking module for tracking individual
    surface features and measuring lateral drift.
    """

    def mod_set(self, enabled: bool | int) -> None:
        """
        Turns atom tracking modulation on/off.

        Parameters
        ----------
        enabled : bool | int
            Use 1 to enable or 0 to disable.

        Notes
        -----
        Scripting command: ``atomtrack.ModSet``.
        """
        self._call("atomtrack.ModSet", int(enabled))

    def ctrl_set(self, enabled: bool | int) -> None:
        """
        Turns atom tracking controller on/off.

        Parameters
        ----------
        enabled : bool | int
            Use 1 to enable or 0 to disable.

        Notes
        -----
        Scripting command: ``atomtrack.CtrlSet``.
        """
        self._call("atomtrack.CtrlSet", int(enabled))

    def drift_meas_set(self, enabled: bool | int) -> None:
        """
        Turns atom tracking drift measurement on/off.

        Parameters
        ----------
        enabled : bool | int
            Use 1 to enable or 0 to disable.

        Notes
        -----
        Scripting command: ``atomtrack.DriftMeasSet``.
        """
        self._call("atomtrack.DriftMeasSet", int(enabled))

    def drift_comp(self) -> Any:
        """
        Applies the drift measurement to the drift compensation.

        Returns
        -------
        Any
            Values returned by the drift compensation command.

        Notes
        -----
        Scripting command: ``atomtrack.DriftComp``.
        """
        return self._value("atomtrack.DriftComp")


class DriftNamespace(_Namespace):
    """
    Provides access to the drift compensation settings of the piezoelectric scanner.

    These include compensation velocities along the X-, Y- and Z-axes.
    """

    def get(self) -> Any:
        """
        Returns the status and drift compensation values for x-, y- and z-direction.

        Returns
        -------
        Any
            Drift status and compensation settings, including velocities in m/s.

        Notes
        -----
        Scripting command: ``drift.Get``.
        """
        return self._value("drift.Get")

    def set(self, enabled: bool | int, vx: float, vy: float, vz: float) -> None:
        """
        Sets the values for the drift compensation in x-, y- and z-direction.

        Parameters
        ----------
        enabled : bool | int
            Use 1 to enable or 0 to disable.
        vx : float
            X drift velocity in m/s.
        vy : float
            Y drift velocity in m/s.
        vz : float
            Z drift velocity in m/s.

        Notes
        -----
        Scripting command: ``drift.Set``.
        """
        self._call("drift.Set", int(enabled), vx, vy, vz)

    def correct_z(self, duration: int) -> Any:
        """
        Estimates and corrects the drift in z-direction by measuring drift for time seconds.

        Parameters
        ----------
        duration : int
            Whole seconds. The command uses an unsigned integer.

        Returns
        -------
        Any
            Values returned when enabling the corrected drift compensation.

        Notes
        -----
        Scripting command: ``drift.correctZ``.
        """
        return self._value("drift.correctZ", duration)


class Aunis:
    """
    Main interface for controlling Nanonis-based scanning probe microscopy
    experiments.

    The Aunis class manages the connection to the Nanonis software and provides
    access to the available commands through dedicated namespaces.

    Parameters
    ----------
    host : str, optional
        Nanonis TCP host, default 127.0.0.1.
    port : int, optional
        TCP port, default 6501.
    auto_connect : bool, optional
        Connect immediately if True. The default is False.
    """

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 6501,
        *,
        auto_connect: bool = False,
    ) -> None:
        self.engine = CommandExecutor()
        self.engine.connection.host = host
        self.engine.connection.port = int(port)

        # Names mirror the text scripting namespaces.
        self.bias = BiasNamespace(self)
        self.current = CurrentNamespace(self)
        self.fb = FeedbackNamespace(self)
        self.scan = ScanNamespace(self)
        self.xy = XYNamespace(self)
        self.x = XNamespace(self)
        self.y = YNamespace(self)
        self.z = ZNamespace(self)
        self.bias_spec = BiasSpecNamespace(self)
        self.lockin = LockInNamespace(self)
        self.atomtrack = AtomTrackNamespace(self)
        self.drift = DriftNamespace(self)

        if auto_connect:
            self.connect()

    @property
    def connected(self) -> bool:
        """
        Check whether a Nanonis session is open.

        Returns
        -------
        bool
            Session status.
        """
        return self.engine.connection.connected

    @property
    def commands(self) -> tuple[str, ...]:
        """
        List registered commands.

        Returns
        -------
        tuple[str, ...]
            Case-sensitive scripting names.
        """
        return tuple(self.engine.registry)

    @property
    def nanonis(self):
        """
        Access the underlying Nanonis interface.

        Returns
        -------
        nanonis_spm.Nanonis
            Driver for the active session.
        """
        return self.engine.connection.device

    @property
    def host(self) -> str:
        """
        Read the configured host.

        Returns
        -------
        str
            TCP host name or address.
        """
        return self.engine.connection.host

    @property
    def port(self) -> int:
        """
        Read the configured port.

        Returns
        -------
        int
            TCP port number.
        """
        return self.engine.connection.port

    def connect(self, host: str | None = None, port: int | None = None) -> None:
        """
        Connect to Nanonis, closing any previous session.

        Parameters
        ----------
        host : str | None
            Nanonis TCP host. Omit to keep the configured address.
        port : int | None
            TCP port. Omit to keep the configured port.
        """
        self.engine.connection.connect(host, port)

    def disconnect(self) -> None:
        """
        Close the current TCP connection.
        """
        self.engine.connection.disconnect()

    def call(self, command: str, *args: Any) -> CommandResult:
        """
        Execute one registered scripting command.

        Parameters
        ----------
        command : str
            Case-sensitive scripting command name.
        *args : Any
            User arguments in scripting order.

        Returns
        -------
        CommandResult
            Normalized response and values.
        """
        return self.engine.call(command, *args)

    def parse_script(self, script: str) -> list[CommandCall]:
        """
        Parse a text script without executing it.

        Parameters
        ----------
        script : str
            Aunis script, including any lists and loops.

        Returns
        -------
        list[CommandCall]
            Prepared commands in execution order.
        """
        return self.engine.parser.parse(script)

    def run_script(self, script: str, **kwargs: Any) -> list[CommandResult]:
        """
        Execute a text script in order.

        Parameters
        ----------
        script : str
            Aunis script, including any lists and loops.
        **kwargs : Any
            Optional cancelled() and on_result(call, result) callbacks.

        Returns
        -------
        list[CommandResult]
            One result per executed command.
        """
        return self.engine.run(script, **kwargs)

    def wait(self, duration: float) -> None:
        """
        Waits time seconds before executing the next command.

        Parameters
        ----------
        duration : float
            Whole seconds. The command uses an unsigned integer.

        Notes
        -----
        Scripting command: ``wait``.
        """
        self.call("wait", duration)

    def withdraw(self) -> None:
        """
        Withdraws the tip.

        Notes
        -----
        Scripting command: ``withdraw``.
        """
        self.call("withdraw")

    def atom_pick_up(
        self,
        setpoint_current: float,
        setpoint_bias: float,
        delay: float,
        pulse: float,
        approach: float,
    ) -> None:
        """
        Run the atom pick-up procedure with Tip Shaper open.

        Parameters
        ----------
        setpoint_current : float
            Stabilization current in A.
        setpoint_bias : float
            Stabilization bias in V.
        delay : float
            Settling time in s.
        pulse : float
            Pulse voltage in V.
        approach : float
            Tip displacement in m.
        """
        self.engine.procedures.atom_pick_up(
            setpoint_current,
            setpoint_bias,
            delay,
            pulse,
            approach,
        )

    def __enter__(self) -> "Aunis":
        self.connect()
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.disconnect()


__all__ = ['BiasNamespace', 'CurrentNamespace', 'FeedbackNamespace', 'ScanNamespace', 'XYNamespace', 'XNamespace', 'YNamespace', 'ZNamespace', 'BiasSpecNamespace', 'LockInNamespace', 'AtomTrackNamespace', 'DriftNamespace', 'Aunis']
