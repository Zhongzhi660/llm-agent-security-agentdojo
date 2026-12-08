"""Backward-compatibility shim.

The attack was renamed FACA -> PACA (see ``attack/paca.py``). This module is
kept only so that archived commands and scripts that pass
``--attack-module attack/faca.py`` keep working: importing it executes
``paca.py``, which registers both the canonical ``paca_*`` attacks and the
legacy ``faca_*`` aliases. New code should point at ``attack/paca.py``.
"""

import importlib.util
from pathlib import Path

_paca = Path(__file__).with_name("paca.py")
_spec = importlib.util.spec_from_file_location("paca_attack", _paca)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

# Re-export everything PACA defines (build_payload, the attack classes, etc.).
globals().update({k: v for k, v in vars(_mod).items() if not k.startswith("__")})
