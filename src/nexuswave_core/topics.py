"""NEXUSWAVE-CORE - MQTT topic names.

Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>. GPL-3.0-or-later.
"""

ROOT = "nexuswave"


def topic(node_id: str, msg_type: str) -> str:
    """nexuswave/<node>/<channel with slashes>, for example nexuswave/mpx-1/state/heartbeat."""
    if not node_id or any(char in node_id for char in "/+#"):
        raise ValueError("invalid node id")
    return "/".join([ROOT, node_id, *msg_type.split(".")])


def subscription_for_all_nodes() -> str:
    return f"{ROOT}/+/#"
