Scripting
=========

Enter one command per line. Command names are case-sensitive. Separate arguments with spaces. Blank lines and lines beginning with ``#`` are ignored. Use SI units unless the command specifies otherwise. Square brackets around argument names in the reference indicate placeholders. A list definition uses literal square brackets.

Commands and arguments
----------------------

In ``bias.Set 0.1``, the first part (``bias``) identifies the group of related commands, called a namespace. The second part (``Set``) specifies the action. The argument ``0.1`` is the desired bias in volts.

The following script sets the bias to 100 mV, increases it by 50 mV and reads back the result.

.. code-block:: text

   bias.Set 0.1
   bias.Add 0.05
   bias.Get

``Set`` specifies a target. ``Add`` specifies how much to change the current value. Here the resulting bias is 150 mV. A negative argument decreases the value.

The ``xy``, ``x``, ``y`` and ``z`` namespaces refer to the tip position. For example, ``xy.Set 2e-9 3e-9`` sets X to 2 nm and Y to 3 nm. Then ``x.Add 100e-12`` moves the tip to X = 2.1 nm while Y stays at 3 nm. Use ``z.Get`` to read the vertical tip position.

Lists and variables
-------------------

Define a list before using it. A ``for`` loop assigns each value to the loop variable in turn. Use a dollar sign to refer to its value. This sequence acquires a scan at each bias. The wait command prevents the next bias change until the scan finishes.

.. code-block:: text

   list voltages [0.1, 0.2, 0.3]
   for voltage in voltages
       bias.Set $voltage
       scan.Start
       scan.Wait
   end

Loops and nested loops
----------------------

A ``loop`` block executes a fixed number of times. Nested loops are also possible. Close each block with its own ``end``. Here the inner loop reads the Z position of the tip three times at each setpoint.

.. code-block:: text

   list currents [50e-12, 100e-12]
   for current in currents
       current.Set $current
       loop 3
           wait 1
           z.Get
       end
   end

Command reference
-----------------

Each entry shows the scripting syntax, a concrete example and its Python equivalent for a connected client named ``aunis``. The values are examples, not instrument limits.

.. include:: _generated/commands.inc

.. _adding-scripting-commands:

Adding Scripting Commands
-------------------------

Structure of a Registry Entry
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The command system works by mapping command names (the text the user writes in the script) to Python functions or class methods. These can be functions or class methods provided by the Python Interface Package for Nanonis (nanonis_spm), or custom, self-implemented functions for more complex tasks.

This mapping is stored in ``FUNCTION_REGISTRY`` in ``src/aunis/core/registry.py``, where each entry describes:

* Which function to call
* What arguments it expects
* Which arguments are user-provided vs. default
* How arguments should be converted (type casting)

.. code-block:: text

   FUNCTION_REGISTRY = {
       "command_name": {
           "func": <function_or_method_reference>,
           "args": {
               "arg1_name": {
                   "type": <Python_type>,
                   "default": <default_value>,
                   "user": <True_or_False>
               },
               "arg2_name": {
                   "type": <Python_type>,
                   "default": <default_value>,
                   "user": <True_or_False>
               },
               ...
           }
       }
   }



Functions and arguments
~~~~~~~~~~~~~~~~~~~~~~~

The ``func`` entry identifies the function or method to execute. For a standalone function, use the function name. For a class method, use the unbound method, for example ``nanonis_spm.Nanonis.Bias_Set``.

The ``args`` dictionary defines the arguments in the order expected by the function.

* ``type`` converts the user input to the required type, such as ``np.int32`` or ``np.float32``.
* When ``user`` is ``True``, the script must supply the argument.
* When ``user`` is ``False``, Aunis supplies the value stored in ``default``.

Examples
~~~~~~~~

These commands are based on Nanonis functions that are provided via the TCP protocol.

.. code-block:: text

       "lockin.FreqSet": {
           "func": nanonis_spm.Nanonis.LockIn_ModPhasFreqSet,
           "args": {
               "Modulator number": {"type": np.int32, "default": 1, "user": False},
               "Frequency (Hz)": {"type": np.float32, "default": 187.0, "user": True},
           },
       }

.. code-block:: text

       "drift.Set": {
           "func": nanonis_spm.Nanonis.Piezo_DriftCompSet,
           "args": {
               "Compensation status": {"type": np.uint32, "default": 1, "user": True},
               "Vx (m/s)": {"type": np.float32, "default": 0.0, "user": True},
               "Vy (m/s)": {"type": np.float32, "default": 0.0, "user": True},
               "Vz (m/s)": {"type": np.float32, "default": 0.0, "user": True},
               "Saturation limit (%)": {"type": np.float32, 
                                        "default": 10.0, "user": False},
           },
       }

This command is based on a custom, self-implemented function.

.. code-block:: text

       "bias.Add": {
           "func": Procedures.add_bias,
           "args": {
               "Bias value (V)": {"type": np.float32, "default": 0.1, "user": True},
           },
       },

Making a Command Available in Python
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Registering ``bias.Add`` makes it available in text scripts and through ``aunis.call("bias.Add", 0.1)``. To offer the shorter form ``aunis.bias.add(0.1)`` and enable autocompletion, define a method in ``BiasNamespace`` in ``src/aunis/aunis.py``.

.. code-block:: python

   def add(self, value: float) -> float:
       return float(self._value("bias.Add", value))

Here, ``_value`` executes the registered command and returns the new bias in volts. For commands that do not return a value, use ``self._call`` instead.
