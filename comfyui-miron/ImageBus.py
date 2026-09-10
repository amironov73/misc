import logging
from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override

logger = logging.getLogger("ComfyUI-miron")

ImageBus = IO.Custom("IMAGE_BUS")


class ImageBusNode(IO.ComfyNode):
    """Узел для сборки изображений в одну шину."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ImageBusNode",
            search_aliases=["image", "bus"],
            display_name="Image Bus",
            description="Packs images to the bus",
            category="utils/images",
            is_output_node=False,
            inputs=[
                ImageBus.Input("bus", optional=True),
                IO.Image.Input("image_0", optional=True),
                IO.Image.Input("image_1", optional=True),
                IO.Image.Input("image_2", optional=True),
                IO.Image.Input("image_3", optional=True),
                IO.Image.Input("image_4", optional=True),
                IO.Image.Input("image_5", optional=True),
                IO.Image.Input("image_6", optional=True),
                IO.Image.Input("image_7", optional=True),
                IO.Image.Input("image_8", optional=True),
            ],
            outputs=[
                ImageBus.Output("bus"),
                IO.Image.Output("image_0"),
                IO.Image.Output("image_1"),
                IO.Image.Output("image_2"),
                IO.Image.Output("image_3"),
                IO.Image.Output("image_4"),
                IO.Image.Output("image_5"),
                IO.Image.Output("image_6"),
                IO.Image.Output("image_7"),
                IO.Image.Output("image_8"),
            ],
        )

    @classmethod
    def execute(cls, bus=None, image_0=None,
                image_1=None, image_2=None,
                image_3=None, image_4=None,
                image_5=None, image_6=None,
                image_7=None, image_8=None) -> IO.NodeOutput:

        data = dict(bus) if bus else {}
        if image_0 is not None: data["image_0"] = image_0
        if image_1 is not None: data["image_1"] = image_1
        if image_2 is not None: data["image_2"] = image_2
        if image_3 is not None: data["image_3"] = image_3
        if image_4 is not None: data["image_4"] = image_4
        if image_5 is not None: data["image_5"] = image_5
        if image_6 is not None: data["image_6"] = image_6
        if image_7 is not None: data["image_7"] = image_7
        if image_8 is not None: data["image_8"] = image_8

        image_0 = data.get("image_0")
        image_1 = data.get("image_1")
        image_2 = data.get("image_2")
        image_3 = data.get("image_3")
        image_4 = data.get("image_4")
        image_5 = data.get("image_5")
        image_6 = data.get("image_6")
        image_7 = data.get("image_7")
        image_8 = data.get("image_8")

        return IO.NodeOutput(data, image_0, image_1, image_2, image_3, image_4,
                             image_5, image_6, image_7, image_8)


# Регистрация узла в ComfyUI
class ImageBusExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            ImageBusNode,
        ]

async def comfy_entrypoint() -> ImageBusExtension:
    return ImageBusExtension()

NODE_CLASS_MAPPINGS = {
    "ImageBusNode": ImageBusNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ImageBusNode": "Image Bus",
}
