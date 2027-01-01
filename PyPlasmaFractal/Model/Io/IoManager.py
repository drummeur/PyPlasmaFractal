import json
from pathlib import Path

from imgui_bundle import portable_file_dialogs as pfd

from .PresetRegistry import PresetRegistry
from .ShaderRegistry import ShaderRegistry
from .TemplateRegistry import TemplateRegistry
from ..Parameter.ShaderFunctionParameters import ShaderParameters


class IoManager:
    # class that handles all filesystem operations

    def __init__(self):
        # types of things we'll read or write:
        # * configs
        #   * presets
        #   * fractal_config.json
        # * shaders
        # * shader descriptions
        # * fonts
        # * videos
        # * images

        self._dialog = None

        # todo: make this work better with the possibility of running the program from different places
        self.root_dir = Path(".").resolve()

        self.resources_dir = self.root_dir / "resources"
        self.fonts_dir = self.resources_dir / "fonts"

        self.builtin_presets_dir = self.resources_dir / "presets"
        self.user_presets_dir = self.root_dir

        self.shaders_dir = self.resources_dir / "shaders"

        self.shaders = ShaderRegistry(self.shaders_dir)
        self.presets = PresetRegistry(self.builtin_presets_dir, self.user_presets_dir)
        self.templates = TemplateRegistry(self.shaders_dir)

    def save_preset(
        self,
        params: ShaderParameters,
        path: Path
    ):
        # todo: error handling
        with path.open("w") as fout:
            json.dump(params.to_dict(), fout, indent=2, sort_keys=True)
