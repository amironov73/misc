import logging
from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override

logger = logging.getLogger("ComfyUI-miron")

MironBus = IO.Custom("MIRON_BUS")

class MironBusPacker(IO.ComfyNode):
    """Узел для сборки параметров в одну шину."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MironBusPacker",
            search_aliases=["bus"],
            display_name="Miron Bus Packer",
            description="Packs parameters to the bus",
            category="utils",
            is_output_node=False,
            inputs=[
                IO.Model.Input("model"),
                IO.Clip.Input("clip"),
                IO.Vae.Input("vae"),
                IO.Int.Input("width"),
                IO.Int.Input("height"),
                IO.Int.Input("seed"),
            ],
            outputs=[
                MironBus.Output("MIRON_BUS"),
            ],
        )

    @classmethod
    def execute(cls, model, clip, vae,
                width, height, seed) -> IO.NodeOutput:
        bus = {
            "model": model,
            "clip": clip,
            "vae": vae,
            "width": width,
            "height": height,
            "seed": seed,
        }

        return IO.NodeOutput(bus)


class MironBusUnpacker(IO.ComfyNode):
    """Узел для распаковки параметров из шины."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MironBusUnpacker",
            search_aliases=["bus"],
            display_name="Miron Bus Unpacker",
            description="Unpacks parameters from the bus",
            category="utils",
            is_output_node=False,
            inputs=[
                MironBus.Input("MIRON_BUS"),
            ],
            outputs=[
                IO.Model.Output("model"),
                IO.Clip.Output("clip"),
                IO.Vae.Output("vae"),
                IO.Int.Output("width"),
                IO.Int.Output("height"),
                IO.Int.Output("seed"),
            ],
        )

    @classmethod
    def execute(cls, bus) -> IO.NodeOutput:
        packed = dict(bus)
        model = packed["model"]
        clip = packed["clip"]
        vae = packed["vae"]
        width = packed["width"]
        height = packed["height"]
        seed = packed["seed"]


        return IO.NodeOutput(model, clip, vae, width, height, seed)

# Регистрация узлов в ComfyUI
class MironBusExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            MironBusPacker,
            MironBusUnpacker,
        ]

async def comfy_entrypoint() -> MironBusExtension:
    return MironBusExtension()

NODE_CLASS_MAPPINGS = {
    "MironBusPacker": MironBusPacker,
    "MironBusUnpacker": MironBusUnpacker,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MironBusPacker": "Miron Bus Packer",
    "MironBusUnpacker": "Miron Bus Unpacker",
}
