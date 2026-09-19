from typing import Any, Optional
from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override


class TypeEraser(IO.ComfyNode):
    """Узел, стирающий тип."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TypeEraser",
            search_aliases=["type", "eraser"],
            display_name="Type Eraser",
            description="Erases type of the parameter.",
            category="utils",
            is_output_node=False,
            inputs=[
                IO.AnyType.Input("value"),
            ],
            outputs=[
                IO.AnyType.Output("value"),
            ],
        )

    # noinspection method-overriding
    @classmethod
    def execute(cls,
                value: Optional[Any]) -> IO.NodeOutput:

        return IO.NodeOutput(value)


# Регистрация узла в ComfyUI
class TypeEraserExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            TypeEraser,
        ]

async def comfy_entrypoint() -> TypeEraserExtension:
    return TypeEraserExtension()

NODE_CLASS_MAPPINGS = {
    "TypeEraser": TypeEraser,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "TypeEraser": "Type Eraser",
}
