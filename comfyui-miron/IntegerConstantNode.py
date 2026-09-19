from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override


class IntegerConstantNode(IO.ComfyNode):
    """Узел для ввода целочисленной константы."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="IntegerConstantNode",
            search_aliases=["integer", "constant"],
            display_name="Integer Constant Node",
            description="Allows to enter integer constant",
            category="utils",
            is_output_node=False,
            inputs=[
                IO.Int.Input("value", default=1),
                IO.Int.Input("minimum", default=0),
                IO.Int.Input("maximum", default=100),
            ],
            outputs=[
                IO.Int.Output("value")
            ],
        )

    # noinspection method-overriding
    @classmethod
    def execute(cls,
                value: int,
                minimum: int,
                maximum: int) -> IO.NodeOutput:

        if value < minimum: value = minimum
        if value > maximum: value = maximum

        return IO.NodeOutput(value)


# Регистрация узла в ComfyUI
class IntegerConstantExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            IntegerConstantNode,
        ]

async def comfy_entrypoint() -> IntegerConstantExtension:
    return IntegerConstantExtension()

NODE_CLASS_MAPPINGS = {
    "IntegerConstantNode": IntegerConstantNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "IntegerConstantNode": "Integer Constant Node",
}
