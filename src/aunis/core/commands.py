"""Shared command execution engine used by Python and GUI frontends."""
from __future__ import annotations
from collections.abc import Callable
from typing import Any
from .exceptions import CommandExecutionError, UnknownCommandError, CommandArgumentError, ScriptCancelled
from .models import CommandCall, CommandResult
from .parser import ScriptParser
from .procedures import Procedures
from .registry import COMMANDS
from .communication import NanonisConnection

class CommandExecutor:
    def __init__(self, connection: NanonisConnection | None = None, registry=None):
        self.connection=connection or NanonisConnection()
        self.registry=dict(registry or COMMANDS)
        self.procedures=Procedures(self)
        self.parser=ScriptParser(self.registry)


    def prepare(self,name: str,user_arguments: tuple[Any,...]) -> CommandCall:
        try: 
            spec=self.registry[name]
        except KeyError as exc: 
            raise UnknownCommandError(name) from exc
        
        expected=sum(arg.user for arg in spec.arguments)
        if len(user_arguments) != expected: 
            raise CommandArgumentError(f"{name} expects {expected} argument(s), got {len(user_arguments)}")

        values=[]; supplied=iter(user_arguments)
        try:
            for arg in spec.arguments: values.append(arg.converter(next(supplied)) if arg.user else arg.default)
        except Exception as exc: raise CommandArgumentError(f"Invalid arguments for {name}: {exc}") from exc

        return CommandCall(name,tuple(values))
    
    def execute(self,call: CommandCall) -> CommandResult:
        try: 
            spec=self.registry[call.name]
        except KeyError as exc: 
            raise UnknownCommandError(call.name) from exc

        if spec.target=="nanonis": 
            function=spec.function.__get__(self.connection.device)
        elif spec.target=="procedures": 
            function=spec.function.__get__(self.procedures)
        else: 
            function=spec.function

        try: 
            raw=function(*call.arguments)
        except CommandExecutionError: 
            raise
        except Exception as exc: 
            raise CommandExecutionError(call.name,str(exc)) from exc

        if raw is None: 
            return CommandResult(call.name)

        if not isinstance(raw,tuple) or len(raw)!=3: 
            return CommandResult(call.name,"",(raw,))

        error,response,values = raw
        if error and (not isinstance(error,(list,tuple)) or any(str(v) for v in error)): 
            raise CommandExecutionError(call.name,error)
        if values is None: 
            normalized=()
        elif isinstance(values,tuple): 
            normalized=values
        elif isinstance(values,list): 
            normalized=tuple(values)
        else: normalized=(values,)

        return CommandResult(call.name,response,normalized)

    def call(self,name: str,*arguments: Any) -> CommandResult:
        return self.execute(self.prepare(name,arguments))

    def run(self,script: str, *, cancelled: Callable[[],bool] | None=None, on_result: Callable[[CommandCall,CommandResult],None] | None=None) -> list[CommandResult]:
        results=[]

        for call in self.parser.parse(script):
            if cancelled and cancelled(): 
                raise ScriptCancelled("Script execution cancelled")
            result=self.execute(call); results.append(result)
            if on_result: 
                on_result(call,result)

        return results


__all__ = ['CommandExecutor']
