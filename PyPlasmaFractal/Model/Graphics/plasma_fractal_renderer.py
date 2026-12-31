import moderngl
import numpy as np

from ..Config import GlslGenerator
from ..Parameter.ShaderFunctionParameters import ShaderParameters

from ..Storage import (
    DictTextFileStorage,


    VariantShaderCache,
    resource_path,
)
from ..TypeModel import (
    ShaderType,
    Vec2,
)


class PlasmaFractalRenderer:
    """
    Handles the rendering process.
    
    Attributes:
        ctx (moderngl.Context): The OpenGL context.
        vbo (moderngl.Buffer): Vertex buffer object storing vertices for a full screen quad.
        vao (moderngl.VertexArray): Vertex array object that defines buffer layouts and shader inputs.
        params (Dict[str, Any]): Configuration dictionary for rendering options.
        shader_cache (VariantShaderCache): Caches and manages shader variants.
    """

    def __init__(self, ctx: moderngl.Context, shader_function_registries):
        """
        Initializes a new instance of the PlasmaFractalRenderer class.

        Args:
            ctx (moderngl.Context): The OpenGL context.

        Returns:
            None
        """
        self.ctx = ctx

        self.vbo = self._create_fullscreen_quad()
        self.program = None
        self.vao = None

        self.scale = Vec2(1.0, 1.0)
        self.warp_scale = Vec2(1.0, 1.0)

        # Get the shaders directory relative to the current script's directory
        shader_base_directory = resource_path('./resources/shaders')

        # Load the shader sources into a dictionary to avoid repeated file system access, when a different shader variant is choosen
        shader_storage = DictTextFileStorage(shader_base_directory, '*.glsl')

        # Provide the shader sources to the cache.
        self.shader_cache = VariantShaderCache(ctx, 'vertex_shader.glsl', 'fragment_shader.glsl', shader_storage)

        self.noise_function_registry = shader_function_registries[ShaderType.NOISE]
        self.blend_function_registry = shader_function_registries[ShaderType.BLEND]
        self.warp_function_registry = shader_function_registries[ShaderType.WARP]
        self.color_function_registry = shader_function_registries[ShaderType.COLOR]

    def _create_fullscreen_quad(self) -> moderngl.Buffer:
        """
        Creates a VBO (Vertex Buffer Object) for a fullscreen quad (two triangles),
        covering the viewport.

        Returns:
            moderngl.Buffer: The created VBO for the fullscreen quad.
        """
        vertices = np.array(
            [
                -1.0,
                -1.0,  # Bottom-left
                1.0,
                -1.0,  # Bottom-right
                -1.0,
                1.0,  # Top-left
                1.0,
                -1.0,  # Bottom-right (repeated)
                1.0,
                1.0,  # Top-right
                -1.0,
                1.0,  # Top-left (repeated)
            ], dtype='f4'
        )

        return self.ctx.buffer(vertices.tobytes())

    def update(
        self,
        params: ShaderParameters,
        feedback_texture,
        noise_time,
        warp_time,
        aspect_ratio
    ):
        if aspect_ratio > 1.0:
            view_scale = Vec2(aspect_ratio, 1.0)
        else:
            view_scale = Vec2(1.0, 1.0 / aspect_ratio)

        noise_function = params.noise.algorithm.value
        blend_function = params.feedback.blend.algorithm.value
        warp_function = params.feedback.warp.algorithm.value
        warp_noise_function = params.feedback.noise.algorithm.value
        color_function = params.color.algorithm.value

        # fragment_template_params = {
        #     "MAIN_RENDER_MODE": "only_warp_noise" if params.feedback.show_only_warp_noise and params.feedback.enable else "normal",
        #     "NOISE_FUNC": noise_function.name,
        #     "NOISE_MIN": noise_function.min,
        #     "NOISE_MAX": noise_function.max,
        #     "FB_ENABLED" : "enabled" if params.feedback.enable else "disabled",
        #     "FB_BLEND_FUNC": blend_function.name,
        #     "FB_BLEND_FUNC_UNIFORMS": GlslGenerator.generate_function_params_uniforms(blend_function),
        #     "FB_BLEND_FUNC_ARGS": GlslGenerator.generate_function_args(blend_function, initial_comma=True),
        #     "FB_WARP_FRACTAL_NOISE_VARIANT": warp_function.noise_variant,
        #     "FB_WARP_NOISE_FUNC": warp_noise_function.name,
        #     "FB_WARP_NOISE_MIN": warp_noise_function.min,
        #     "FB_WARP_NOISE_MAX": warp_noise_function.max,
        #     "FB_WARP_XFORM_FUNC": warp_function.name,
        #     "FB_WARP_FUNC_UNIFORMS": GlslGenerator.generate_function_params_uniforms(warp_function),
        #     "FB_WARP_FUNC_ARGS": GlslGenerator.generate_function_args(warp_function, initial_comma=True),
        #     "COLOR_FUNC": color_function.name,
        #     "COLOR_FUNC_UNIFORMS": GlslGenerator.generate_function_params_uniforms(color_function),
        #     "COLOR_FUNC_ARGS": GlslGenerator.generate_function_args(color_function, initial_comma=True),
        #     "FB_COLOR_ADJUST_ENABLED": "enabled" if params.color.feedback.enable else "disabled"
        # }



        self.program, _ = self.shader_cache.get_or_create_program()#fragment_template_params=fragment_template_params)
        self.vao = self.shader_cache.get_or_create_vao(self.program, self.vbo, "in_pos")


        attributes = [
            'brightness',
            'contrast_steepness',
            'contrast_midpoint',
        ]

        noise_attributes = [
            'octaves',
            'gain',
            'time_scale_factor',
            'position_scale_factor',
            'rotation_angle_increment',
            'time_offset_increment',
        ]

        # variance is only actually used as part of the number generation in the cellular_3d shaders,
        # and so it gets optimized out of the other shaders, causing a KeyError.
        # so, only make it available if the cellular_3d noise algorithm is being used
        # if params.noise.noise_algorithm == "cellular_3d":
        #     noise_attributes.append("variance")
        # elif "variance" in noise_attributes:
        #     noise_attributes.remove("variance")

        if params.feedback.show_only_warp_noise and params.feedback.enable:
            self._new_set_warp_uniforms(params, noise_attributes, warp_time, view_scale)
        else:
            self.program["u_time"] = noise_time

            for attr in attributes:
                self.program[f"u_{attr}"] = params.color[attr].value

            for attr in noise_attributes:
                self.program[f"u_{attr}"] = params.noise[attr].value

            self.program["u_scale"] = (params.noise.scale.value * view_scale.x, params.noise.scale.value * view_scale.y)

            if params.feedback.enable:
                self._new_set_warp_uniforms(params, noise_attributes, warp_time, view_scale)

                self.program["u_directional_warp"] = params.feedback.warp.offset.value

                self._set_function_uniforms(warp_function)
                self._set_function_uniforms(blend_function)

                feedback_texture.use(location=0)

                if params.color.feedback.enable:
                    self.program["u_feedback_hue_shift"] = params.color.feedback.hue_shift.value / 50
                    self.program["u_feedback_saturation"] = params.color.feedback.saturation.value / 50

            self._set_function_uniforms(color_function)

    def _new_set_warp_uniforms(self, params, noise_attributes, warp_time, view_scale):
        for attr in noise_attributes:
            self.program[f"u_warp_{attr}"] = params.feedback.noise[attr].value

        self.program["u_warp_scale"] = (params.feedback.noise.scale.value * view_scale.x, params.feedback.noise.scale.value * view_scale.y)

        self.program["u_warp_time"] = warp_time

    def _get_uniform_prefix(self, function):
        lookup = {
            "warp": "u_warp",
            "color": "u_color",
            "blend": "u_blend",
        }

        return lookup[function.category]

    def _set_function_uniforms(self, function):
        names = GlslGenerator.get_function_params_uniform_names(function)

        prefix = self._get_uniform_prefix(function)

        for param in function.uniform_params():
            self.program[f"{prefix}_{param.name}"] = param.value


    @property
    def current_vao(self):
        """
        Returns the current vertex array object.

        Returns:
            moderngl.VertexArray: The current VAO used in rendering.
        """
        return self.vao
