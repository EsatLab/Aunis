"""Optional PySide6 GUI frontend for Aunis.

Importing this package has no side effects. Use :func:`main`, ``aunis-gui``, or
``python -m aunis.gui`` to start the application.
"""


def main() -> int:
    """Launch the Aunis desktop application."""
    from .app import main as run

    return run()


__all__ = ["main"]
