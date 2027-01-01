"""Aunis exception hierarchy."""
class AunisError(Exception):
    """Base class for all Aunis errors."""

class ConnectionError(AunisError):
    """Raised when a connection cannot be established or is unavailable."""

class UnknownCommandError(AunisError, KeyError):
    """Raised when a command is not registered."""

class CommandArgumentError(AunisError, TypeError):
    """Raised when command arguments are invalid."""

class CommandExecutionError(AunisError, RuntimeError):
    """Raised when a device reports a command error."""
    def __init__(self, command: str, error):
        self.command = command
        self.error = error
        super().__init__(f"{command}: {error}")

class ScriptSyntaxError(AunisError, ValueError):
    """Raised when a text script is syntactically invalid."""
    def __init__(self, errors: list[str]):
        self.errors = tuple(errors)
        super().__init__("\n".join(errors))

class ScriptCancelled(AunisError):
    """Raised when script execution is cancelled."""


__all__ = ['AunisError', 'ConnectionError', 'UnknownCommandError', 'CommandArgumentError', 'CommandExecutionError', 'ScriptSyntaxError', 'ScriptCancelled']
