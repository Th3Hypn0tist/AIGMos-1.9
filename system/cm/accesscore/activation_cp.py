# deps: []
# libs: []
# target: CP
"""Private CPython/Linux writer for A19-073/075, UNLOCKED.

Trusted installation directory and exclusive runtime ownership required.
No concurrent external configuration edits are supported. No general
write API, path supplied by CS, or ability to disable AC.
"""

import json
import os
import stat
import tempfile


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate configuration key")
        result[key] = value
    return result


def _canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False,
                      separators=(",", ":"), ensure_ascii=True)


def persist_activation(root, expected_root):
    """Persist only ac.enabled false -> true; True means durable success.

    Any exception or False is treated as an uncertain commit by the
    caller, which must latch closed until restart.
    """
    config_dir = os.path.join(root, "config")
    path = os.path.join(config_dir, "config.json")
    temporary = None
    directory = None
    try:
        # No symlink or special-file config, and no shared hardlink.
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "r", encoding="utf-8") as stream:
            info = os.fstat(stream.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                    or info.st_uid != os.geteuid()):
                return False
            current = json.load(stream, object_pairs_hook=_unique)
        if (type(current) is not dict or _canonical(current) != _canonical(expected_root)
                or type(current.get("ac")) is not dict
                or current["ac"].get("enabled") is not False):
            return False
        current["ac"]["enabled"] = True
        payload = _canonical(current) + "\n"
        directory = os.open(config_dir, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        fd, temporary = tempfile.mkstemp(prefix=".ac-activate-", dir=config_dir)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            # mkstemp creates a private 0600 file; do not broaden access.
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        latest = os.stat(path, follow_symlinks=False)
        if (latest.st_dev, latest.st_ino, latest.st_mtime_ns, latest.st_size,
                latest.st_ctime_ns) != (info.st_dev, info.st_ino, info.st_mtime_ns,
                                        info.st_size, info.st_ctime_ns):
            return False
        os.replace(temporary, path)
        temporary = None
        os.fsync(directory)
        return True
    except (OSError, ValueError, TypeError):
        return False
    finally:
        if temporary is not None:
            try:
                os.unlink(temporary)
            except OSError:
                pass
        if directory is not None:
            os.close(directory)
