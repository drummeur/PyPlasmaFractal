import math
import random

from Model.Parameter.Parameter import (
    AlgorithmParameter,
    AngleParameter,
    BoolParameter,
    FloatParameter,
    IntParameter,
    ParameterGroup,
    Vec2Parameter,
)
from Model.TypeModel import ShaderType

_noise_descriptions = {
    "algorithm": [
        "The algorithm used to generate the noise.",
        "Different algorithms produce different patterns."
    ],
    "speed": [
        "The speed of the noise.",
        "Higher values result in faster movement."
    ],
    "scale": [
        "The scale of the noise.",
        "Higher values result in smaller details."
    ],
    "variance": [
        "The variance of the noise.",
        "Higher values result in more variation in the pattern."
    ],
    "octaves": [
        "The number of noise octaves for fractal generation.",
        "Higher values increase detail but are more computationally intensive."
    ],
    "gain": [
        "Multiplicative factor applied to the noise produced in each octave."
    ],
    "position_scale_factor": [
        "The position scale applied to each octave."
    ],
    "rotation_angle_increment": [
        "The rotation applied to each octave."
    ],
    "time_scale_factor": [
        "The time scaling factor applied to each octave."
    ],
    "time_offset_increment": [
        "The time offset applied to each octave."
    ],
    "time_offset": [
        "The initial offset applied to noise generation.",
        "Note: not implemented."
    ]
}

_color_descriptions = {
    "brightness": [
        "Adjust the brightness of the grayscale noise, before any colorization is applied.",
        "Higher values increase the overall intensity of the noise pattern."
    ],
    "contrast_steepness": [
        "Set the contrast steepness of the grayscale noise, before any colorization is applied.",
        "Higher values result in sharper contrasts between light and dark areas."
    ],
    "contrast_midpoint": [
        "Adjust the contrast midpoint of the grayscale noise, before any colorization is applied.",
        "Higher values shift the midpoint towards the brighter end of the intensity range."
    ],
    "hue_shift": [
        "Shift the hue of the feedback frame, which causes the hue to change over time."
    ],
    "saturation": [
        "Adjust the saturation of the feedback frame, which causes the saturation to gradually change over time."
    ]
}

class NoiseParameters(ParameterGroup):
    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self._registry = registry[ShaderType.NOISE]
        noise_default = self._registry["perlin_3d"]

        self.algorithm:AlgorithmParameter
        self.speed: FloatParameter
        self.scale: FloatParameter
        self.variance: FloatParameter
        self.octaves: IntParameter
        self.gain: FloatParameter
        self.position_scale_factor: FloatParameter
        self.rotation_angle_increment: AngleParameter
        self.time_scale_factor: FloatParameter
        self.time_offset_increment: FloatParameter
        self.time_offset: FloatParameter

        self.insert(AlgorithmParameter(name:="algorithm", "Algorithm", _noise_descriptions[name], ShaderType.NOISE, noise_default))
        self.insert(FloatParameter(name:="speed", "Speed", _noise_descriptions[name], False, 0.01, 10.0, 1.0))
        self.insert(FloatParameter(name:="scale", "Scale", _noise_descriptions[name], True, 0.01, 100.0, 2.0))
        self.insert(FloatParameter(name:="variance", "Variance", _noise_descriptions[name], False, 0.0, 1.0, 0.0))
        self.insert(IntParameter(name:="octaves", "Octaves", _noise_descriptions[name], 1, 12, 1))
        self.insert(FloatParameter(name:="gain", "Gain", _noise_descriptions[name], False, 0.1, 1.0, 0.5))
        self.insert(FloatParameter(name:="position_scale_factor", "Position Scale", _noise_descriptions[name], False, 0.1, 10.0, 2.0))
        self.insert(AngleParameter(name:="rotation_angle_increment", "Rotation", _noise_descriptions[name], True, -math.pi, math.pi, 0.0))
        self.insert(FloatParameter(name:="time_scale_factor", "Time Scale", _noise_descriptions[name], False, 0.1, 2.0, 1.0))
        self.insert(FloatParameter(name:="time_offset_increment", "Time Offset Increment", _noise_descriptions[name], False, 0.0, 20.0, 0.0))
        self.insert(FloatParameter(name:="time_offset", "Time Offset", _noise_descriptions[name], False, 0.0, 100.0, 0.0))

    def randomize(self, randomization_parameters):
        self.algorithm.value = random.choice(self._registry.functions)

        super().randomize(randomization_parameters)

    def apply_preset(self, preset):
        self.algorithm.value = self._registry[preset[self.name][self.algorithm.name]["name"]]

        super().apply_preset(preset)

class BlendParameters(ParameterGroup):

    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self._registry = registry[ShaderType.BLEND]
        blend_default = self._registry["linear"]

        self.algorithm: AlgorithmParameter

        self.insert(AlgorithmParameter("algorithm", "Algorithm", "", ShaderType.BLEND, blend_default))

    def randomize(self, randomization_parameters):
        self.algorithm.value = random.choice(self._registry.functions)

        for param in self:
            param.randomize(randomization_parameters)

    def apply_preset(self, preset):
        self.algorithm.value = self._registry[preset[self.name][self.algorithm.name]["name"]]

        super().apply_preset(preset)


class BlurParameters(ParameterGroup):

    def __init__(self, name, display_name):
        super().__init__(name, display_name)

        self.enable:BoolParameter
        self.radius: IntParameter
        self.power: FloatParameter

        self.insert(BoolParameter("enable", "Enable Blur", "", False))
        self.insert(IntParameter("radius", "Radius", "", 1, 16, 2))
        self.insert(FloatParameter("power", "Strength", "", False, 0.1, 20.0, 1.0))


class WarpParameters(ParameterGroup):
    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self._registry = registry[ShaderType.WARP]

        warp_default = self._registry["offset_deriv"]

        self.offset: Vec2Parameter
        self.algorithm: AlgorithmParameter

        self.insert(Vec2Parameter("offset", "Warp Offset", "", -1, 1, (0, 0)))
        self.insert(AlgorithmParameter("algorithm", "Warp Algorithm", "", ShaderType.WARP, warp_default))

    def randomize(self, randomization_parameters):
        self.algorithm.value = random.choice(self._registry.functions)

        super().randomize(randomization_parameters)

    def apply_preset(self, preset):
        self.algorithm.value = self._registry[preset[self.name][self.algorithm.name]["name"]]

        super().apply_preset(preset)

class FeedbackParameters(ParameterGroup):
    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self.enable: BoolParameter
        self.show_only_warp_noise: BoolParameter

        self.blend: BlendParameters
        self.blur: BlurParameters
        self.noise: NoiseParameters
        self.warp: WarpParameters

        self.insert(BoolParameter("enable", "Enable Feedback", "", False, allow_randomize=False))
        self.insert(BoolParameter("show_only_warp_noise", "Show Only Warp Noise", "", False, allow_randomize=False))

        self.insert(BlendParameters("blend", "Blend", registry))
        self.insert(BlurParameters("blur", "Blur"))
        self.insert(NoiseParameters("noise", "Noise", registry))
        self.insert(WarpParameters("warp", "Warp", registry))

        # self.noise.gain.value = 0.3
        # self.noise.time_offset_increment.value = 12.0


class RecordingParameters:
    def __init__(self):
        pass


class FeedbackColorParameters(ParameterGroup):

    def __init__(self, name, display_name):
        super().__init__(name, display_name)

        self.enable: BoolParameter
        self.hue_shift: FloatParameter
        self.saturation: FloatParameter

        self.insert(BoolParameter("enable", "Enable", "", False))
        self.insert(FloatParameter(name:="hue_shift", "Hue Shift", _color_descriptions[name], False, -1.0, 1.0, 0.0))
        self.insert(FloatParameter(name:="saturation", "Saturation Adjust", _color_descriptions[name], False, -1.0, 1.0, 0.0))


class ColorParameters(ParameterGroup):

    def __init__(self, name, display_name, registry):
        super().__init__(name, display_name)

        self._registry = registry[ShaderType.COLOR]
        colorization_default = self._registry["grayscale"]

        self.brightness: FloatParameter
        self.contrast_steepness: FloatParameter
        self.contrast_midpoint: FloatParameter
        self.algorithm: AlgorithmParameter

        self.feedback: FeedbackColorParameters

        self.insert(FloatParameter(name:="brightness", "Brightness", _color_descriptions[name], False, 0.0, 2.0, 1.0))
        self.insert(FloatParameter(name:="contrast_steepness", "Contrast", _color_descriptions[name], False, 0.001, 50.0, 10.0))
        self.insert(FloatParameter(name:="contrast_midpoint", "Contrast Midpoint", _color_descriptions[name], False, 0.0, 1.0, 0.5))
        # todo: sigmoid contrast plot
        # f(x) = brightness * (1.0 / (1.0 + math.exp(-contrast_steepness * (x - contrast_midpoint))))
        self.insert(AlgorithmParameter("algorithm", "Algorithm", "", ShaderType.COLOR, colorization_default))

        self.insert(FeedbackColorParameters("feedback", "Feedback Color Adjust"))

    def randomize(self, randomization_parameters):
        self.algorithm.value = random.choice(self._registry.functions)

        super().randomize(randomization_parameters)

    def apply_preset(self, preset):
        self.algorithm.value = self._registry[preset[self.name][self.algorithm.name]["name"]]

        super().apply_preset(preset)


class RandomizationParameters:

    def __init__(self):
        pass


class ShaderParameters:
    def __init__(self, registry):
        self._registry = registry
        self._noise = NoiseParameters("noise", "Noise", registry)
        self._feedback = FeedbackParameters("feedback", "Feedback", registry)
        self._color = ColorParameters("color", "Color", registry)
        
        self._randomization = RandomizationParameters()

        self.speed = FloatParameter("speed", "Speed", "", True, 0.01, 10.0, 1.0)
        self.paused = BoolParameter("paused", "Pause", "", False)

    @property
    def noise(self):
        return self._noise

    @property
    def feedback(self):
        return self._feedback

    @property
    def color(self):
        return self._color
    
    @property
    def randomization(self):
        return self._randomization

    def randomize(self):
        self.noise.randomize(self.randomization)
        self.feedback.randomize(self.randomization)
        self.color.randomize(self.randomization)

    def reset(self):
        self.noise.reset()
        self.feedback.reset()
        self.color.reset()
        self.speed.reset()

    def apply_preset(self, preset: dict):
        self.reset()

        # todo: exception handling
        self.speed.value = preset["speed"]

        self.noise.apply_preset(preset)
        self.feedback.apply_preset(preset)
        self.color.apply_preset(preset)

    def to_dict(self):
        preset = {
            "speed": self.speed.value,
            "noise": self.noise.to_dict(),
            "feedback": self.feedback.to_dict(),
            "color": self.color.to_dict()
        }

        return preset