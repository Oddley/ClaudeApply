"""Turn an uncaught exception into one plain-language message that names the fix."""

import subprocess


def plain_message(err: BaseException) -> str:
    if isinstance(err, subprocess.TimeoutExpired):
        return (f"The PDF renderer did not finish within {err.timeout:g} seconds. Close other browser "
                "windows and try again, or set [render] browser in me/config.toml to a different renderer.")
    if type(err).__module__.split(".")[0] == "pypdf":
        return (f"A PDF file could not be read or written ({err}). Try the build again; if it keeps "
                "failing, run check-env and try a different renderer.")
    if isinstance(err, FileNotFoundError):
        return f"File not found: {err.filename or err}"
    if isinstance(err, PermissionError):
        return f"Permission denied: {err.filename or err}. Close any program using the file and try again."
    if isinstance(err, RuntimeError) and str(err):
        return str(err)
    return f"Unexpected {type(err).__name__}: {err}"
