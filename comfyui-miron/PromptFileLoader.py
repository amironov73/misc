import os
import logging
from comfy_api.latest import ComfyExtension, io
from typing_extensions import override

logger = logging.getLogger("ComfyUI-miron")
basedir: str = os.path.dirname(__file__)

class PromptFileLoader(io.ComfyNode):
    """Загружает текст промпта из файла."""

    @classmethod
    def define_schema(cls):
        prompts_dir = os.path.join(basedir, "prompts")
        logger.info(f"Prompts dir: {prompts_dir}, exists: {os.path.exists(prompts_dir)}")
        files = [f for f in os.listdir(prompts_dir) if f.endswith(".txt")]
        logger.info(f"Files found: {len(files)}")

        return io.Schema(
            node_id="PromptFileLoader",
            search_aliases=["prompt", "loader"],
            display_name="Prompt File Loader",
            description="Load the prompt from text file.",
            category="utils",
            is_output_node=False,
            inputs=[
                io.Combo.Input("name", options=files),
            ],
            outputs=[
                io.String.Output("prompt"),
            ],
        )

    # noinspection method-overriding
    @classmethod
    def execute(cls, name: str) -> io.NodeOutput:
        file_path = os.path.join(basedir, "prompts", name)
        logger.info(f"File path: {file_path}")
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
        except Exception as e:
            content = f"[Error reading file: {str(e)}]"

        return io.NodeOutput(content)


# Регистрация узла в ComfyUI
class PromptFileLoaderExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[io.ComfyNode]]:
        return [
            PromptFileLoader,
        ]

async def comfy_entrypoint() -> PromptFileLoaderExtension:
    return PromptFileLoaderExtension()

NODE_CLASS_MAPPINGS = {
    "PromptFileLoader": PromptFileLoader,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "PromptFileLoader": "Prompt File Loader",
}
