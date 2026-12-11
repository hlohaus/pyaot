"""pyaot - a small ahead-of-time compiler for a subset of Python."""
from .compiler import CompileError, compile_file, compile_source

__all__ = ["CompileError", "compile_file", "compile_source"]
__version__ = "0.1.0"
