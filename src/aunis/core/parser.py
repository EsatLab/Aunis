"""Parser for the text scripting language."""
from __future__ import annotations
import ast, numbers, re, shlex
from .models import CommandCall, CommandSpec
from .exceptions import ScriptSyntaxError, UnknownCommandError, CommandArgumentError

class ScriptParser:
    def __init__(self, registry: dict[str,CommandSpec]):
        self.registry=registry
        self._variable=re.compile(r"\$([A-Za-z_]\w*)|\{([A-Za-z_]\w*)\}")

    def parse(self, script: str) -> list[CommandCall]:
        lines=[line.strip() for line in script.splitlines() if line.strip() and not line.lstrip().startswith("#")]
        errors=self.validate(lines)
        if errors: raise ScriptSyntaxError(errors)
        calls,index=self._parse_block(lines,0,{}, {})
        if index != len(lines): raise ScriptSyntaxError(["Unexpected trailing block terminator"] )
        return calls

    def validate(self, lines: list[str]) -> list[str]:
        errors=[]; stack=[]; lists=set(); scopes=[set()]
        for number,line in enumerate(lines,1):
            if line.startswith("list "):
                try:
                    _,name,rhs=line.split(None,2); self._list(rhs); lists.add(name)
                except Exception: errors.append(f"Line {number}: invalid list syntax -> {line}")
                continue
            if line.startswith("loop "):
                p=line.split();
                if len(p)!=2 or not p[1].isdigit(): errors.append(f"Line {number}: invalid loop syntax -> {line}")
                stack.append("loop"); scopes.append(set(scopes[-1])); continue
            if line.startswith("for "):
                p=line.split()
                if len(p)!=4 or p[2]!="in" or p[3] not in lists: errors.append(f"Line {number}: invalid for syntax -> {line}")
                stack.append("for"); scope=set(scopes[-1]);
                if len(p)>1: scope.add(p[1])
                scopes.append(scope); continue
            if line=="end":
                if not stack: errors.append(f"Line {number}: 'end' without opener")
                else: stack.pop(); scopes.pop()
                continue
            try: parts=shlex.split(line)
            except ValueError as exc: errors.append(f"Line {number}: {exc}"); continue
            if not parts: continue
            name=parts[0]
            if name not in self.registry: errors.append(f"Line {number}: unknown command '{name}'"); continue
            expected=sum(a.user for a in self.registry[name].arguments)
            if len(parts)-1 != expected: errors.append(f"Line {number}: {name} expects {expected} argument(s), got {len(parts)-1}")
            for token in parts[1:]:
                for match in self._variable.finditer(token):
                    var=match.group(1) or match.group(2)
                    if var not in scopes[-1]: errors.append(f"Line {number}: undefined variable '${var}'")
        if stack: errors.append("Unclosed block detected")
        return errors

    def _list(self,text):
        value=ast.literal_eval(text)
        if not isinstance(value,list) or any(isinstance(v,bool) or not isinstance(v,numbers.Real) for v in value): raise ValueError
        return value

    def _substitute(self,token,variables):
        return self._variable.sub(lambda m:str(variables[m.group(1) or m.group(2)]),token)

    def _block_end(self,lines,start):
        depth=0
        for i in range(start,len(lines)):
            if lines[i].startswith(("loop ","for ")): depth+=1
            elif lines[i]=="end":
                if depth==0: return i
                depth-=1
        raise ScriptSyntaxError(["Unclosed block detected"] )

    def _parse_block(self,lines,index,lists,variables):
        result=[]
        while index<len(lines):
            line=lines[index]
            if line=="end": return result,index+1
            if line.startswith("list "):
                _,name,rhs=line.split(None,2); lists[name]=self._list(rhs); index+=1; continue
            if line.startswith("loop "):
                end=self._block_end(lines,index+1); body=lines[index+1:end]
                block,_=self._parse_block(body,0,dict(lists),dict(variables)); result.extend(block*int(line.split()[1])); index=end+1; continue
            if line.startswith("for "):
                _,var,_,list_name=line.split(); end=self._block_end(lines,index+1); body=lines[index+1:end]
                for value in lists[list_name]:
                    scope=dict(variables); scope[var]=value; block,_=self._parse_block(body,0,dict(lists),scope); result.extend(block)
                index=end+1; continue
            parts=shlex.split(line); name=parts[0]; spec=self.registry[name]; supplied=iter(self._substitute(v,variables) for v in parts[1:]); args=[]
            try:
                for arg in spec.arguments: args.append(arg.converter(next(supplied)) if arg.user else arg.default)
            except Exception as exc: raise CommandArgumentError(f"Invalid arguments for {name}: {exc}") from exc
            result.append(CommandCall(name,tuple(args))); index+=1
        return result,index


__all__ = ['ScriptParser']
