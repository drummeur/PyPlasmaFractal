from pathlib import Path

from imgui_bundle import (
    imgui,
    imgui_ctx,
    portable_file_dialogs as pfd
)

from Model.Io import IoManager
from Model.Io.PresetRegistry import PresetRegistry
from Model.Parameter.ShaderFunctionParameters import ShaderParameters


class PresetsTab:
    def __init__(
        self,
        ioman: IoManager,
        params: ShaderParameters
    ):
        self.ioman = ioman
        self.presets: PresetRegistry = self.ioman.presets
        self.params = params

        self.index = 0
        self.key = self.presets.keys()[0]

        self._dialog = None

    def _apply_selected_preset(self):
        self.params.apply_preset(self.presets[self.key])

    def show(self):
        width, height = imgui.get_content_region_avail()
        style = imgui.get_style()
        button_height = imgui.calc_text_size("Load").y + 4 * style.frame_padding.y
        size = imgui.ImVec2(width, height - button_height)

        with imgui_ctx.begin_list_box("##presets", size) as lb_presets:
            if lb_presets:
                for n, item in enumerate(self.presets.keys()):
                    clicked, *args = imgui.selectable(
                        item,
                        (n == self.index),
                        flags=imgui.SelectableFlags_.allow_double_click
                    )

                    if clicked:
                        self.index = n
                        self.key = item

                        if imgui.is_mouse_double_clicked(0):
                            self._apply_selected_preset()

        if imgui.button("Load"):
            self._apply_selected_preset()

        imgui.same_line()
        if imgui.button("Save"):
            self._dialog = pfd.save_file(
                "Save Preset",
                str(self.ioman.user_presets_dir / "preset.json"),
                [
                    "JSON Files (*.json)",
                    "*.json",
                    "All Files (*.*)",
                    "*"
                ]
            )

        if self._dialog is not None and self._dialog.ready():
            result = self._dialog.result()
            if result:
                self.ioman.save_preset(self.params, Path(result))

            self._dialog = None

