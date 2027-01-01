Graphical interface
===================

.. image:: _static/gui2.png
   :alt: Aunis — main window
   :width: 540px

Status
------

Displays whether the connection to the Nanonis software is established.

* If connected, the current bias voltage and setpoint current are shown.
* Feedback control can be toggled ON/OFF by pressing the button next to the Feedback label.
* To establish a connection, press the Connect button.
* TCP parameters can be configured under Settings.

Scripting
---------

Provides a text area for entering and executing script commands.

* Enter one or more commands (see :doc:`scripting`).
* The system performs a syntax check before execution to ensure that all commands are valid.
* Press Run to execute commands sequentially.
* Press Stop to halt execution (note: the current command runs to completion).
* Use the File menu to save or load scripts.

Suggested commands appear while typing. Use arrow keys and Tab to select a suggestion.

Tip Manipulation
----------------

Enables manual movement of the tip along the x, y, and z directions.

* Set the desired step size in the Step Size box.
* Move the tip by pressing the directional buttons:
* X+ / X− → Moves the tip in the x-direction.
* Y+ / Y− → Moves the tip in the y-direction.
* Z+ / Z− → Moves the tip in the z-direction.
* Each button press adjusts the tip position by the preset step size.

.. important::

   Switch feedback off before direct Z motion. The movement buttons send relative displacements in pm converted to metres.

.. image:: _static/gui3.png
   :alt: Aunis — tip manipulation
   :width: 540px

Atom pick-up
------------

Enables atom pick-up by adjusting the tip height and applying a bias voltage pulse. The tip stabilization point can be changed to predefined values.

* Set the current and bias voltage for stabilizing the tip in the Setpoint box.
* Set the pulse voltage and approach distance in the Pick Up Procedure box.
* Press the Run button to execute the procedure. After successful completion, Aunis restores the previous bias, current setpoint and Tip Shaper settings.

.. important::

   The Tip Shaper module must be open for the atom pick-up to work properly. Check the instrument settings if the procedure is interrupted.

.. image:: _static/gui4.png
   :alt: Aunis — atom pick-up
   :width: 540px

Settings
--------

Provides configuration options for the TCP connection with the Nanonis software.

.. image:: _static/gui5.png
   :alt: Aunis — TCP settings
   :width: 540px
