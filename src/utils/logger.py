import sys

_debug_mode = False

def set_debug(enabled: bool):
    global _debug_mode
    _debug_mode = enabled

def debug(message: str):
    if _debug_mode:
        print(f"DEBUG: {message}")

def error(message: str):
    # Errors are always printed
    print(f"ERROR: {message}", file=sys.stderr)
