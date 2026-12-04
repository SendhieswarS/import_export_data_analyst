import ctypes
import os
import shutil
import subprocess

def _get_short_path(long_path):
    get_short_path_name = ctypes.windll.kernel32.GetShortPathNameW
    get_short_path_name.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint]
    get_short_path_name.restype = ctypes.c_uint
    short_path = ctypes.create_unicode_buffer(32768)
    if get_short_path_name(long_path, short_path, len(short_path)):
        return short_path.value
    return long_path

_curr_hadoop = os.environ.get("HADOOP_HOME", r"C:\Setup Files\hadoop")
if _curr_hadoop.lower().endswith(r"\bin"):
    _curr_hadoop = _curr_hadoop[:-4]

os.environ["HADOOP_HOME"] = _get_short_path(_curr_hadoop)
_hadoop_bin = os.path.join(os.environ["HADOOP_HOME"], "bin")

if "PATH" in os.environ and _hadoop_bin not in os.environ["PATH"]:
    os.environ["PATH"] += os.pathsep + _hadoop_bin


HADOOP_ERROR_MARKERS = (
    "hadoop common not found",
    "failed on connection exception",
    "connection refused",
)


def _run_hadoop_command(command, **kwargs):
    check = kwargs.pop("check", False)
    if os.name == "nt":
        executable = shutil.which(command[0])
        if executable is None:
            raise FileNotFoundError(command[0])

        get_short_path_name = ctypes.windll.kernel32.GetShortPathNameW
        get_short_path_name.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint]
        get_short_path_name.restype = ctypes.c_uint
        short_path = ctypes.create_unicode_buffer(32768)
        if get_short_path_name(executable, short_path, len(short_path)):
            executable = short_path.value

        command = subprocess.list2cmdline([executable, *command[1:]])
        result = subprocess.run(command, shell=True, **kwargs)
    else:
        result = subprocess.run(command, **kwargs)

    stderr = result.stderr or ""
    if isinstance(stderr, bytes):
        stderr = stderr.decode(errors="replace")
    has_hadoop_error = any(marker in stderr.lower() for marker in HADOOP_ERROR_MARKERS)
    if check and result.returncode != 0:
        raise subprocess.CalledProcessError(
            result.returncode or 1,
            command,
            output=result.stdout,
            stderr=result.stderr,
        )
    return result

def upload_to_hdfs(local_path, hdfs_path):
    """Uploads a file to HDFS using the Hadoop command line."""
    try:
        # Check if Hadoop is accessible
        _run_hadoop_command(["hadoop", "version"], check=True, capture_output=True)
        
        # Create directory if it doesn't exist
        hdfs_dir = hdfs_path.rsplit('/', 1)[0]
        _run_hadoop_command(["hdfs", "dfs", "-mkdir", "-p", hdfs_dir], check=True, capture_output=True)
        
        # Put the file
        result = _run_hadoop_command(["hdfs", "dfs", "-put", "-f", local_path, hdfs_path], check=True, capture_output=True, text=True)
        
        return {
            "status": "success",
            "message": f"Successfully uploaded {local_path} to HDFS at {hdfs_path}"
        }
    except subprocess.CalledProcessError as e:
        return {
            "status": "error",
            "message": f"HDFS Command Error: {e.stderr if e.stderr else str(e)}"
        }
    except FileNotFoundError:
         return {
            "status": "error",
            "message": "Hadoop commands not found. Please ensure Hadoop is installed and in your PATH."
        }

def list_hdfs_dir(hdfs_path):
    """Lists contents of an HDFS directory."""
    try:
        result = _run_hadoop_command(["hdfs", "dfs", "-ls", hdfs_path], check=True, capture_output=True, text=True)
        return {
            "status": "success",
            "output": result.stdout
        }
    except subprocess.CalledProcessError as e:
        return {
            "status": "error",
            "message": f"HDFS Command Error: {e.stderr if e.stderr else str(e)}"
        }
    except FileNotFoundError:
         return {
            "status": "error",
            "message": "Hadoop commands not found. Please ensure Hadoop is installed and in your PATH."
        }
