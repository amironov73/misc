from typing import Any, Optional
from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override


class CircuitBreaker(IO.ComfyNode):
    """Узел-прерыватель."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="CircuitBreaker",
            search_aliases=["circuit", "breaker"],
            display_name="Circuit Breaker",
            description="Allows to break the circuit.",
            category="utils",
            is_output_node=False,
            inputs=[
                IO.AnyType.Input("value"),
                IO.Boolean.Input("pass_through", default=True),
            ],
            outputs=[
                IO.AnyType.Output("value"),
            ],
        )

    # noinspection method-overriding
    @classmethod
    def execute(cls,
                value: Optional[Any],
                pass_through: bool) -> IO.NodeOutput:

        return IO.NodeOutput(value if pass_through else None)


# Регистрация узла в ComfyUI
class CircuitBreakerExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            CircuitBreaker,
        ]

async def comfy_entrypoint() -> CircuitBreakerExtension:
    return CircuitBreakerExtension()

NODE_CLASS_MAPPINGS = {
    "CircuitBreaker": CircuitBreaker,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "CircuitBreaker": "Circuit Breaker",
}
