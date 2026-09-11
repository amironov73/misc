from typing import Any, Optional
from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override


class NoneNode(IO.ComfyNode):
    """Узел, отдающий None."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="NoneNode",
            search_aliases=["none"],
            display_name="None Node",
            description="Always outputs None as AnyType. Connect to any input that accepts an optional value to pass an explicit empty.",
            category="utils",
            is_output_node=False,
            inputs=[],
            outputs=[
                IO.AnyType.Output("value")
            ],
        )

    @classmethod
    def execute(cls) -> IO.NodeOutput:

        return IO.NodeOutput(None)


# Регистрация узла в ComfyUI
class NoneExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            NoneNode,
        ]

async def comfy_entrypoint() -> NoneExtension:
    return NoneExtension()

NODE_CLASS_MAPPINGS = {
    "NoneNode": NoneNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "NoneNode": "None Node",
}
