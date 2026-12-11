import ctypes
import fcntl
import os
import shutil
import subprocess
from contextlib import contextmanager
from pathlib import Path
from tempfile import mkdtemp


LSREGISTER = (
    "/System/Library/Frameworks/CoreServices.framework/Frameworks/"
    "LaunchServices.framework/Support/lsregister"
)
RENAME_SWAP = 0x02
RENAME_EXCL = 0x04


@contextmanager
def lock_directory(directory: Path):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def publish_app(staged: Path, target: Path) -> bool:
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise ValueError(f"Expected an app directory at {target}")

    replacing = target.is_dir()
    rename = ctypes.CDLL(None, use_errno=True).renamex_np
    rename.argtypes = (ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint)
    rename.restype = ctypes.c_int
    flags = RENAME_SWAP if replacing else RENAME_EXCL
    if rename(os.fsencode(staged), os.fsencode(target), flags):
        errno = ctypes.get_errno()
        raise OSError(errno, f"Could not replace {target}: {os.strerror(errno)}")
    return replacing


def install_app(app: Path, directory: Path):
    target = directory / app.name
    with lock_directory(directory):
        staging = Path(mkdtemp(prefix=".MacDevIcons-", dir=directory))
        staged = staging / target.name
        keep_backup = False
        try:
            shutil.copytree(app, staged)
            subprocess.run(["/usr/bin/codesign", "--verify", "--strict", str(staged)], check=True)
            replacing = publish_app(staged, target)
            try:
                subprocess.run([LSREGISTER, "-R", "-f", str(target)], check=True)
            except BaseException:
                try:
                    if replacing:
                        publish_app(staged, target)
                    else:
                        target.rename(staged)
                except (OSError, ValueError) as error:
                    keep_backup = True
                    raise OSError(f"Could not roll back installation. Check {staging}: {error}") from error
                raise
        finally:
            if not keep_backup:
                shutil.rmtree(staging)
    subprocess.run(["/usr/bin/killall", "Finder"], check=False)
