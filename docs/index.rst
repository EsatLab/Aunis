Aunis
=====

.. raw:: html

   <div class="welcome">
     <img src="_static/aunis.svg" width="118" alt="Aunis">
     <div><h2>Automate scanning probe microscopy experiments.</h2>
     <p>Control Nanonis from the graphical interface, a text script or Python.</p>
     <p><small>Developed by the <a href="http://www.esat-lab.com/">Esat Lab</a> at the Peter Grünberg Institute for Quantum Nanoscience (PGI-3), Forschungszentrum Jülich.</small></p></div>
   </div>

Overview
--------

Aunis is a scripting and automation framework for Nanonis™-based scanning probe microscopy experiments. It is built around the nanonis_spm Python library and provides convenient access to commonly used functions through both a graphical user interface and a Python API.

The Aunis scripting interface is designed for quick and flexible automation. It uses a compact, easy-to-read syntax and supports variables, lists, loops, and nested loops, allowing both simple procedures and more complex sequences to be implemented efficiently.

The graphical user interface and the Python API are equally supported access points to the same underlying framework. In addition to script editing and execution, the GUI provides interfaces for tasks such as tip manipulation and atom pickup. The modular structure of Aunis also makes it straightforward to add new commands and functionality.

.. only:: not manual

   :doc:`start` · :doc:`gui` · :doc:`scripting` · :doc:`python` · :doc:`api`

   .. image:: _static/gui2.png
      :alt: Aunis graphical interface
      :width: 580px

   Key features
   ------------

   **Text Scripting Interface**

   * Command names are mapped to Python functions or class methods.
   * Supported functions can be:

     * Provided by the Python Interface Package for Nanonis (``nanonis_spm``).
     * Custom, self-implemented functions for more complex tasks.

   * Extensibility:

     * New commands can be :ref:`easily added <adding-scripting-commands>`.
     * No prior knowledge of a programming language is required to write scripts.

   * Script execution:

     * A syntax check is performed before script execution.
     * Nested loops are supported for advanced automation routines.
     * Scripts can iterate over lists. A ``for`` loop can be nested inside another ``for`` loop or combined with a fixed-count ``loop``.
     * Autocomplete assists you while writing scripts by suggesting available commands.

   **Aunis Python API**

   * The Python API provides direct programmatic access to the same commands used by the scripting interface and GUI.
   * Commands are organized into intuitive namespaces, making them easy to discover through Python autocompletion.

   How to cite Aunis
   -----------------

   If you use Aunis in your scientific work, please cite the software.

   **Suggested citation**

   .. code-block:: bibtex

      @software{Aunis,
        title  = {{Aunis}: A Python framework for automating
                  {Nanonis}-based scanning probe microscopy experiments},
        author = {Esat, Taner},
        year   = {2027},
        url    = {https://github.com/EsatLab/Aunis}
      }

   Support and contributions
   -------------------------

   Questions, suggestions and contributions are welcome. If you encounter a bug
   or would like to propose a new feature, please
   `open an issue <https://github.com/EsatLab/Aunis/issues>`_ or contact Taner Esat
   at **t.esat [at] fz-juelich.de**.

   When reporting a problem, please include your Aunis version and a short
   example that reproduces the issue.

   License
   -------

   Aunis is licensed under the GNU General Public License v3.0
   (GPL-3.0-only). :download:`Read the full license <../LICENSE>` or
   visit the `GitHub repository <https://github.com/EsatLab/Aunis>`_.

.. toctree::
   :hidden:
   :maxdepth: 2

   start
   gui
   scripting
   python

.. only:: not manual

   .. toctree::
      :hidden:

      api
