"""NEXUSWAVE-CORE - MQTT topic names.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

import re

ROOT = "nexuswave"
NODE_ID = re.compile(r"[a-z0-9-]+")


def topic(node_id: str, msg_type: str) -> str:
    """nexuswave/<node>/<channel with slashes>, for example nexuswave/mpx-1/state/heartbeat."""
    if not isinstance(node_id, str) or NODE_ID.fullmatch(node_id) is None:
        raise ValueError("invalid node id: only lower-case letters, digits and hyphens are allowed")
    return "/".join([ROOT, node_id, *msg_type.split(".")])


def subscription_for_all_nodes() -> str:
    return f"{ROOT}/+/#"
