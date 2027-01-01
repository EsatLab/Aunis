Python API
==========

The Aunis Python API provides direct programmatic access to the same commands used by the scripting interface and GUI. For example, ``aunis.bias.get()`` reads the sample bias and ``aunis.z.get()`` reads the vertical tip position.

Connecting to Nanonis
---------------------

A connection can be created and individual commands can then be called directly:

.. code-block:: python

   from aunis import Aunis

   aunis = Aunis("127.0.0.1", 6501)
   aunis.connect()

   aunis.bias.set(0.1)
   print(aunis.z.get())  # Vertical tip position in metres

   aunis.disconnect()

Using the context manager
-------------------------

Alternatively, the API can be used with a ``with`` statement. This automatically closes the connection when the block is exited, including when an error occurs:

.. code-block:: python

   from aunis import Aunis

   with Aunis("127.0.0.1", 6501) as aunis:
       aunis.bias.set(0.1)
       print(aunis.z.get())  # Vertical tip position in metres

Command namespaces
------------------

Aunis groups related commands into **namespaces**. In ``aunis.bias.set(0.1)``, ``aunis`` is the connected client, ``bias`` selects the sample bias, and ``set(0.1)`` sets it to 0.1 V. In an editor with autocompletion, type ``aunis.bias.`` to see the available methods.

.. code-block:: python

   aunis.bias.set(0.100)           # Set the bias to 100 mV
   voltage = aunis.bias.get()      # Read the bias in volts
   voltage = aunis.bias.add(0.050) # Increase it by 50 mV to 150 mV
   voltage = aunis.bias.add(-0.02) # Decrease it by 20 mV to 130 mV

Use ``set()`` to specify the target value and ``add()`` to specify a change. Each call to ``add()`` reads the current value, adds the signed argument and applies the result. The argument uses the same units as the quantity. For example, ``aunis.current.add(10e-12)`` increases the tunnelling current setpoint by 10 pA.

The available namespaces are grouped by task.

* **Junction settings** — ``bias`` controls the sample bias, ``current`` the tunnelling current setpoint and ``fb`` the Z feedback loop.
* **Tip position** — ``xy`` reads or sets both lateral coordinates. Use ``x`` or ``y`` to move along one lateral axis and ``z`` to read or change the vertical position.
* **Measurements** — ``scan`` controls the scan frame and image acquisition, ``bias_spec`` bias spectroscopy and ``lockin`` the lock-in settings.
* **Tracking and drift** — ``atomtrack`` controls atom tracking and ``drift`` controls drift compensation.

From text scripts to Python
---------------------------

Python follows the same command order as text scripts. Camel-case names become snake_case. For example, ``biasSpec.LimitsSet`` becomes ``aunis.bias_spec.limits_set()``.

.. code-block:: python

   aunis.bias_spec.limits_set(-0.1, 0.1)  # biasSpec.LimitsSet
   limits = aunis.bias_spec.limits_get()  # biasSpec.LimitsGet
   aunis.lockin.phase_set(90.0)           # lockin.PhaseSet

Combining commands
------------------

Commands can be combined with standard Python functionality:

.. code-block:: python

   from aunis import Aunis

   with Aunis("127.0.0.1", 6501) as aunis:
       for voltage in [0.05, 0.10, 0.15]:
           aunis.bias.set(voltage)
           print(voltage, aunis.z.get())

Executing text scripts
----------------------

Existing Aunis scripts can also be executed through the Python API:

.. code-block:: python

   from aunis import Aunis

   script = """
   list voltages [0.05, 0.10, 0.15]

   for voltage in voltages
       bias.Set $voltage
   end
   """

   with Aunis("127.0.0.1", 6501) as aunis:
       aunis.run_script(script)

Use ``Aunis().parse_script(script)`` to check and expand a script without a connection. Parsing does not establish whether the values are appropriate for the microscope.

Direct driver access
--------------------

While connected, ``aunis.nanonis`` gives access to the underlying driver. Direct calls bypass Aunis command validation and return the driver’s native response.

.. only:: manual

   See the `online API reference <https://esatlab.github.io/Aunis/api.html>`_ for all public classes, methods and properties.

.. only:: not manual

   See the :doc:`api` for all public classes, methods and properties.
