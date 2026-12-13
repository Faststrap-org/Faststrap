"""Zero-dependency agent-native discovery and schema helpers for Faststrap."""

from .core import (
    AgentManifest,
    agent_action,
    build_agent_manifest,
    export_form_schema,
    export_table_schema,
    mount_agent_manifest,
)

__all__ = [
    "AgentManifest",
    "agent_action",
    "build_agent_manifest",
    "export_form_schema",
    "export_table_schema",
    "mount_agent_manifest",
]
