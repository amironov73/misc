from typing import Any, Optional
from torch import Tensor
from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override


MironBus = IO.Custom("MIRON_BUS")

# Кастомный тип для Bus-словаря
BusDict = dict[str, Any]


class MironBusNode(IO.ComfyNode):
    """Узел для сборки параметров в одну шину."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MironBusNode",
            search_aliases=["bus"],
            display_name="Miron Bus",
            description="Packs/unpacks parameters to the bus",
            category="utils",
            is_output_node=False,
            inputs=[
                MironBus.Input("bus", optional=True),
                IO.String.Input("prompt", optional=True),
                IO.Model.Input("model", optional=True),
                IO.Clip.Input("clip", optional=True),
                IO.Conditioning.Input("positive", optional=True),
                IO.Conditioning.Input("negative", optional=True),
                IO.Vae.Input("vae", optional=True),
                IO.Int.Input("width", optional=True),
                IO.Int.Input("height", optional=True),
                IO.Int.Input("seed", optional=True),
                IO.Noise.Input("noise", optional=True),
                IO.Guider.Input("guider", optional=True),
                IO.Sampler.Input("sampler", optional=True),
                IO.Sigmas.Input("sigmas", optional=True),
                IO.Latent.Input("latent", optional=True),
            ],
            outputs=[
                MironBus.Output("bus"),
                IO.String.Output("prompt"),
                IO.Model.Output("model"),
                IO.Clip.Output("clip"),
                IO.Conditioning.Output("positive"),
                IO.Conditioning.Output("negative"),
                IO.Vae.Output("vae"),
                IO.Int.Output("width"),
                IO.Int.Output("height"),
                IO.Int.Output("seed"),
                IO.Noise.Output("noise"),
                IO.Guider.Output("guider"),
                IO.Sampler.Output("sampler"),
                IO.Sigmas.Output("sigmas"),
                IO.Latent.Output("latent"),
            ],
        )

    # noinspection method-overriding
    @classmethod
    def execute(cls, bus: Optional[BusDict] = None,
                prompt: Optional[str] = None,
                model: Optional[Any] = None,
                clip: Optional[Any] = None,
                positive: Optional[list[Any]] = None,
                negative: Optional[list[Any]] = None,
                vae: Optional[Any] = None,
                width: Optional[int] = None,
                height: Optional[int] = None,
                seed: Optional[int] = None,
                noise: Optional[Any] = None,
                guider: Optional[Any] = None,
                sampler: Optional[Any] = None,
                sigmas: Optional[Any] = None,
                latent: Optional[dict[str, Tensor]] = None) -> IO.NodeOutput:

        data: BusDict = dict(bus) if bus else {}
        if prompt: data["prompt"] = prompt
        if model is not None: data["model"] = model
        if clip is not None: data["clip"] = clip
        if positive is not None: data["positive"] = positive
        if negative is not None: data["negative"] = negative
        if vae is not None: data["vae"] = vae
        if width: data["width"] = width
        if height: data["height"] = height
        if seed: data["seed"] = seed
        if noise is not None: data["noise"] = noise
        if guider is not None: data["guider"] = guider
        if sampler is not None: data["sampler"] = sampler
        if sigmas is not None: data["sigmas"] = sigmas
        if latent is not None: data["latent"] = latent

        prompt = data.get("prompt")
        model = data.get("model")
        clip = data.get("clip")
        positive = data.get("positive")
        negative = data.get("negative")
        vae = data.get("vae")
        width = data.get("width")
        height = data.get("height")
        seed = data.get("seed")
        noise = data.get("noise")
        guider = data.get("guider")
        sampler = data.get("sampler")
        sigmas = data.get("sigmas")
        latent = data.get("latent")

        return IO.NodeOutput(data, prompt, model, clip, positive, negative,
                             vae, width, height, seed, noise, guider,
                             sampler, sigmas, latent)


# Регистрация узла в ComfyUI
class MironBusExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            MironBusNode,
        ]

async def comfy_entrypoint() -> MironBusExtension:
    return MironBusExtension()

NODE_CLASS_MAPPINGS = {
    "MironBusNode": MironBusNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MironBusNode": "Miron Bus",
}
