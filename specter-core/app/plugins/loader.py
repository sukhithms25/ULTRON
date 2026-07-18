import os
import yaml
from typing import List, Dict
from .interface import Plugin, SimplePluginMetadata, BasePlugin
from app.utils.logging import get_logger

logger = get_logger("app.plugins.loader")

class PluginLoader:
    """
    Scans, parses, and loads external system modules from target directories dynamically.
    """
    def __init__(self, plugins_dir: str = None):
        if not plugins_dir:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            plugins_dir = os.path.join(base_dir, "plugins")
        self.plugins_dir = plugins_dir
        self._loaded_plugins: Dict[str, Plugin] = {}

    def discover_and_load(self) -> List[Plugin]:
        logger.info(f"Scanning for plugins inside: '{self.plugins_dir}'")
        if not os.path.exists(self.plugins_dir):
            logger.warning(f"Plugin registry path not found: '{self.plugins_dir}'")
            return []

        loaded = []
        for item in os.listdir(self.plugins_dir):
            item_path = os.path.join(self.plugins_dir, item)
            if os.path.isdir(item_path):
                manifest_path = os.path.join(item_path, "manifest.yaml")
                if os.path.exists(manifest_path):
                    try:
                        plugin = self._load_plugin_from_manifest(manifest_path)
                        self._loaded_plugins[plugin.metadata.name] = plugin
                        loaded.append(plugin)
                        logger.info(f"Discovered plugin: '{plugin.metadata.name}' (v{plugin.metadata.version})")
                    except Exception as e:
                        logger.error(f"Error reading plugin manifest at {manifest_path}: {e}")
        return loaded

    def _load_plugin_from_manifest(self, manifest_path: str) -> Plugin:
        with open(manifest_path, "r") as f:
            data = yaml.safe_load(f)
            
        metadata = SimplePluginMetadata(
            name=data.get("name", "unnamed"),
            version=str(data.get("version", "1.0")),
            author=data.get("author", "Specter"),
            dependencies=data.get("dependencies", []),
            permissions=data.get("permissions", [])
        )
        
        plugin = BasePlugin(metadata)
        plugin.load()
        plugin.initialize()
        return plugin

    def get_plugin(self, name: str) -> Plugin:
        if name not in self._loaded_plugins:
            raise KeyError(f"Plugin '{name}' not found.")
        return self._loaded_plugins[name]

    def list_plugins(self) -> List[Plugin]:
        return list(self._loaded_plugins.values())
