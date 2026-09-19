from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override

MiniMaxBus = IO.Custom("MINIMAX_BUS")


class MiniMaxH3Bus(IO.ComfyNode):
    """Узел для сборки параметров MiniMax H3 в одну шину."""

    # noinspection unresolved-references
    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MiniMaxH3Bus",
            search_aliases=["MiniMax", "H3"],
            display_name="MiniMax H3 Bus",
            description="Packs MiniMax H3 parameters to the bus",
            category="utils",
            is_output_node=False,
            inputs=[
                MiniMaxBus.Input("bus", optional=True),
                IO.String.Input("prompt", optional=True),
                IO.Model.Input("model", optional=True),
                IO.Clip.Input("clip", optional=True),
                IO.Conditioning.Input("positive", optional=True),
                IO.Conditioning.Input("negative", optional=True),
                IO.Vae.Input("video_vae", optional=True),
                IO.Vae.Input("audio_vae", optional=True),
                IO.Int.Input("width", optional=True),
                IO.Int.Input("height", optional=True),
                IO.Int.Input("seed", optional=True),
                IO.Float.Input("fps", optional=True),
                IO.Noise.Input("noise", optional=True),
                IO.Guider.Input("guider", optional=True),
                IO.Sampler.Input("sampler", optional=True),
                IO.Sigmas.Input("sigmas", optional=True),
                IO.Latent.Input("latent", optional=True),
            ],
            outputs=[
                MiniMaxBus.Output("bus"),
                IO.String.Output("prompt"),
                IO.Model.Output("model"),
                IO.Clip.Output("clip"),
                IO.Conditioning.Output("positive"),
                IO.Conditioning.Output("negative"),
                IO.Vae.Output("video_vae"),
                IO.Vae.Output("audio_vae"),
                IO.Int.Output("width"),
                IO.Int.Output("height"),
                IO.Int.Output("seed"),
                IO.Float.Output("fps"),
                IO.Noise.Output("noise"),
                IO.Guider.Output("guider"),
                IO.Sampler.Output("sampler"),
                IO.Sigmas.Output("sigmas"),
                IO.Latent.Output("latent"),
            ],
        )

    # noinspection method-overriding
    @classmethod
    def execute(cls, bus=None, prompt=None, model=None,
                clip=None, positive=None, negative=None,
                video_vae=None, audio_vae=None, width=None,
                height=None, seed=None, fps=None,
                noise=None, guider=None, sampler=None,
                sigmas=None, latent=None) -> IO.NodeOutput:

        data = dict(bus) if bus else {}
        if prompt: data["prompt"] = prompt
        if model: data["model"] = model
        if clip: data["clip"] = clip
        if positive: data["positive"] = positive
        if negative: data["negative"] = negative
        if video_vae: data["video_vae"] = video_vae
        if audio_vae: data["audio_vae"] = audio_vae
        if width: data["width"] = width
        if height: data["height"] = height
        if seed: data["seed"] = seed
        if fps: data["fps"] = fps
        if noise: data["noise"] = noise
        if guider: data["guider"] = guider
        if sampler: data["sampler"] = sampler
        if sigmas is not None: data["sigmas"] = sigmas
        if latent: data["latent"] = latent

        prompt = data.get("prompt")
        model = data.get("model")
        clip = data.get("clip")
        positive = data.get("positive")
        negative = data.get("negative")
        video_vae = data.get("video_vae")
        audio_vae = data.get("audio_vae")
        width = data.get("width")
        height = data.get("height")
        seed = data.get("seed")
        fps = data.get("fps")
        noise = data.get("noise")
        guider = data.get("guider")
        sampler = data.get("sampler")
        sigmas = data.get("sigmas")
        latent = data.get("latent")

        return IO.NodeOutput(data, prompt, model, clip, positive, negative,
                             video_vae, audio_vae, width, height, seed, fps,
                             noise, guider, sampler, sigmas, latent)


# Регистрация узла в ComfyUI
class MiniMaxH3BusExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            MiniMaxH3Bus,
        ]

async def comfy_entrypoint() -> MiniMaxH3BusExtension:
    return MiniMaxH3BusExtension()

NODE_CLASS_MAPPINGS = {
    "MiniMaxH3Bus": MiniMaxH3Bus,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MiniMaxH3Bus": "MiniMax H3 Bus",
}
