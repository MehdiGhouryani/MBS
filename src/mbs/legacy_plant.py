"""Integrity-checked loader for the selected V1.0.15 CVS kernel in V1.0.21."""
from __future__ import annotations

import gzip
import hashlib
import sys
import types
from functools import lru_cache
from pathlib import Path

PORTABLE_SNAPSHOT_VERSION = "1.0.21"
ARCHIVED_CVS_KERNEL_VERSION = "1.0.15"
ARCHIVED_CVS_KERNEL_ARCHIVE = "MBS_TARGET_PLANT_V1_0_15.py.gz"
EXPECTED_SOURCE_SHA256 = "1ce938e851034e12d08427e36c3c1c4b3fa89de41e5e73ae5fa89f9d245c90b3"


@lru_cache(maxsize=1)
def load_target_plant_module():
    root = Path(__file__).resolve().parents[2]
    archive = root / "legacy" / ARCHIVED_CVS_KERNEL_ARCHIVE
    source = gzip.decompress(archive.read_bytes())
    digest = hashlib.sha256(source).hexdigest()
    if digest != EXPECTED_SOURCE_SHA256:
        raise RuntimeError(f"legacy plant kernel SHA-256 mismatch: {digest}")
    name = "_mbs_v1_0_15_legacy_plant"
    module = types.ModuleType(name)
    module.__file__ = str(archive)
    sys.modules[name] = module
    exec(compile(source.decode("utf-8"), module.__file__, "exec"), module.__dict__)
    return module


def load_target_plant_class():
    return load_target_plant_module().TargetPlant10Storage2Algebraic


def load_target_plant():
    return load_target_plant_class()()
