Getting started
===============

Aunis requires Python 3.10 or later. To communicate with a microscope, use a Nanonis Mimea system with the programming interface enabled.

Installation
------------

From the repository root, install Aunis into the environment used by your editor or notebook kernel. For the graphical interface and Python API, run

.. code-block:: bash

   python -m pip install -e ".[gui]"

For the Python API alone, use the following command.

.. code-block:: bash

   python -m pip install -e .

An editable installation uses your working copy. Omit ``-e`` for a regular installation. No changes to PYTHONPATH are needed.

Launching the GUI
-----------------

Run any one of these commands. The last one requires the repository root as the working directory.

.. code-block:: bash

   aunis-gui
   python -m aunis.gui
   python run_gui.py

First connection
----------------

Enable the TCP interface in Nanonis. In Settings, enter the matching host and port. The Python defaults are 127.0.0.1 and 6501. Press Connect and check the displayed bias and current. To read the bias in the script editor, enter ``bias.Get`` and press Run.

.. important::

   Examples that change setpoints, move the tip or initiate measurements affect the connected instrument. Check the settings and units before running them. Use the Nanonis simulator for practice. The documentation and tests require no instrument.

If the connection fails, check that Nanonis is listening on the configured port and that the port is available. If Python cannot import Aunis, verify that the interpreter is the one used for installation.
