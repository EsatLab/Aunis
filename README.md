# Aunis

[![GPL-3.0-only](https://img.shields.io/badge/license-GPL--3.0--only-445566)](LICENSE)

Aunis is a scripting and automation framework for Nanonis™-based scanning probe microscopy experiments. It is built around the nanonis_spm Python library and provides convenient access to commonly used functions through both a graphical user interface and a Python API.

Developed by the [Esat Lab](http://www.esat-lab.com/) at the Peter Grünberg Institute for Quantum Nanoscience (PGI-3), Forschungszentrum Jülich.

[Documentation](https://esatlab.github.io/Aunis/) · [Offline manual](src/aunis/resources/manual.pdf) · [Changelog](CHANGELOG.md)

![Aunis graphical interface](docs/_static/gui2.png)

## Installation

Use Python 3.10 or later. Run these commands from the repository root in your preferred environment.

```bash
python -m pip install -e ".[gui]"
aunis-gui
```

You can also run `python -m aunis.gui` or `python run_gui.py`. For the Python API alone, use `python -m pip install -e .`. The core requires NumPy, SciPy and nanonis-spm. The GUI uses PySide6.

## Reading the bias voltage

Enable the programming interface in Nanonis and match its TCP host and port. In the GUI, press Connect and run the following command.

```text
bias.Get
```

The Python equivalent uses a context manager to close the connection.

```python
from aunis import Aunis

with Aunis("127.0.0.1", 6501) as aunis:
    print(aunis.bias.get())
```

Check units and setpoints before running scripts. The example in scripts/example.txt changes bias and initiates scans. Try it in Nanonis simulation mode first.

## Citation

Cite the version used as described in [CITATION.cff](CITATION.cff).

## Support and contributions

Questions, suggestions and contributions are welcome. If you encounter a bug or would like to propose a new feature, please [open an issue](https://github.com/EsatLab/Aunis/issues) or contact Taner Esat at **t.esat [at] fz-juelich.de**.

When reporting a problem, please include your Aunis version and a short example that reproduces the issue.

## License

Aunis is licensed under the [GNU General Public License v3.0](LICENSE) (GPL-3.0-only).
