import logging
from pathlib import Path
from string import Template

logger = logging.getLogger(__name__)

class TemplateRegistry:

    def __init__(self, shaders_dir: Path):
        self._shaders_dir = shaders_dir
        self._templates: dict[str, Path] = {}
        self._cache: dict[str, str] = {}

        self._load_templates()

    def __getitem__(self, key: str):
        if key not in self._cache:
            self._load(key)

        return self._cache[key]

    def _load_templates(self):
        for x in self._shaders_dir.rglob("*.glsl"):
            self._templates[x.name] = x

    def _load(self, key):
        self._cache[key] = self._templates[key].read_text()