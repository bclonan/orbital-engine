from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType
from typing import Any

from orbit_contracts import PluginAuthMode, PluginDescriptor, PluginKind

from .base import PluginContext


class PluginRegistry:
    def __init__(self, base_path: Path) -> None:
        self.base_path = base_path
        self.plugins_path = base_path / "plugins"
        self.state_path = base_path / "data" / "artifacts" / "plugins"
        self.state_path.mkdir(parents=True, exist_ok=True)
        self._descriptors: dict[str, tuple[PluginDescriptor, Path]] = {}
        self._instances: dict[str, Any] = {}
        self._discover()

    def _discover(self) -> None:
        if not self.plugins_path.exists():
            return
        for manifest_path in self.plugins_path.glob("*/*/plugin.json"):
            raw = json.loads(manifest_path.read_text(encoding="utf-8"))
            descriptor = PluginDescriptor(
                id=raw["id"],
                name=raw["name"],
                kind=PluginKind(raw["kind"]),
                version=raw["version"],
                description=raw["description"],
                auth_mode=PluginAuthMode(raw.get("auth_mode", "none")),
                capabilities=raw.get("capabilities", []),
                default_symbols=raw.get("default_symbols", []),
                config_fields=raw.get("config_fields", []),
                sandbox_safe=raw.get("sandbox_safe", True),
            )
            self._descriptors[descriptor.id] = (descriptor, manifest_path.parent)

    def list_plugins(self, kind: PluginKind | None = None) -> list[PluginDescriptor]:
        descriptors = [entry[0] for entry in self._descriptors.values()]
        if kind is None:
            return sorted(descriptors, key=lambda item: (item.kind, item.name))
        return sorted((item for item in descriptors if item.kind == kind), key=lambda item: item.name)

    def get(self, plugin_id: str) -> Any:
        if plugin_id in self._instances:
            return self._instances[plugin_id]
        descriptor, plugin_path = self._descriptors[plugin_id]
        manifest = json.loads((plugin_path / "plugin.json").read_text(encoding="utf-8"))
        module = self._load_module(plugin_id, plugin_path / manifest["module"])
        plugin_cls = getattr(module, manifest["class"])
        instance = plugin_cls(
            descriptor,
            PluginContext(
                base_path=self.base_path,
                plugin_path=plugin_path,
                state_path=self.state_path / plugin_id,
            ),
        )
        self._instances[plugin_id] = instance
        return instance

    def get_market_plugin(self, plugin_id: str) -> Any:
        plugin = self.get(plugin_id)
        if plugin.descriptor.kind != PluginKind.MARKET_DATA:
            raise ValueError(f"{plugin_id} is not a market-data plugin.")
        return plugin

    def get_execution_plugin(self, plugin_id: str) -> Any:
        plugin = self.get(plugin_id)
        if plugin.descriptor.kind != PluginKind.EXECUTION:
            raise ValueError(f"{plugin_id} is not an execution plugin.")
        return plugin

    def _load_module(self, plugin_id: str, module_path: Path) -> ModuleType:
        spec = importlib.util.spec_from_file_location(f"orbit_plugin_{plugin_id.replace('-', '_')}", module_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load plugin module for {plugin_id}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
