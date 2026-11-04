import logging
from typing import Any, Optional
from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override

logger = logging.getLogger("ComfyUI-miron")
frozen_value : Optional[Any] = None

class ValueFreezer(IO.ComfyNode):
    """Узел, замораживающий значение."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="ValueFreezer",
            search_aliases=["value", "freeze"],
            display_name="Value Freezer",
            description="Freezes the given value.",
            category="utils",
            is_output_node=False,
            inputs=[
                IO.AnyType.Input("value"),
                IO.Boolean.Input("is_frozen"),
            ],
            outputs=[
                IO.AnyType.Output("value"),
            ],
        )

    # noinspection method-overriding
    @classmethod
    def execute(cls, value: Optional[Any], is_frozen: bool) -> IO.NodeOutput:

        global frozen_value

        result = value

        if is_frozen:
            if frozen_value is None:
                frozen_value = value
                logger.info(f"Freezing \"{value}\"")

            result = frozen_value
            logger.info(f"Got frozen value \"{value}\"")

        else:
            frozen_value = value
            logger.info(f"Freezing \"{value}\"")

        if result is None:
            result = value

        return IO.NodeOutput(result)


# Регистрация узла в ComfyUI
class ValueFreezerExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            ValueFreezer,
        ]

async def comfy_entrypoint() -> ValueFreezerExtension:
    return ValueFreezerExtension()

NODE_CLASS_MAPPINGS = {
    "ValueFreezer": ValueFreezer,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "Value Freezer": "Value Freezer",
}
