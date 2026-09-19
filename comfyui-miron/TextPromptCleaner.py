import re
from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override

class TextPromptCleaner(IO.ComfyNode):
    """Узел, очищающий промпт от лишних пробелов"""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="TextPromptCleaner",
            search_aliases=["text", "prompt", "clean"],
            display_name="Text Prompt Cleaner",
            description="Cleans the prompt of extra spaces (e.g., leading, trailing, or double spaces).",
            category="utils/text",
            is_output_node=False,
            inputs=[
                IO.String.Input("text"),
            ],
            outputs=[
                IO.AnyType.Output("clean_text"),
            ],
        )

    # noinspection method-overriding
    @classmethod
    def execute(cls,
                text: str) -> IO.NodeOutput:
        cleaned_lines = []
        
        # Разбираем текст построчно
        for line in text.splitlines():
            # Обрезаем пробелы по краям строки
            stripped_line = line.strip()
            
            # Пропускаем пустые строки и строки, начинающиеся с //
            if not stripped_line or stripped_line.startswith("//"):
                continue
                
            cleaned_lines.append(stripped_line)
            
        # Собираем обратно, используя пробел или перенос строки (на ваш выбор). 
        # Для промптов ComfyUI обычно лучше объединять через пробел или запятую.
        # Ниже используется перевод строки
        result_text = "\n".join(cleaned_lines)
        
        # На всякий случай подчищаем двойные пробелы, которые могли образоваться
        result_text = re.sub(r'\s{2,}', ' ', result_text).strip()
        
        return IO.NodeOutput(result_text)

# Регистрация узла в ComfyUI
class TextPromptCleanerExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            TextPromptCleaner,
        ]

async def comfy_entrypoint() -> TextPromptCleanerExtension:
    return TextPromptCleanerExtension()

NODE_CLASS_MAPPINGS = {
    "TextPromptCleaner": TextPromptCleaner
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "TextPromptCleaner": "Text Prompt Cleaner (Filters //)"
}
