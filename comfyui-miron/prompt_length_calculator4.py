import os
import re
import logging
from tokenizers import Tokenizer
from server import PromptServer
from comfy_api.latest import ComfyExtension, IO, UI
from typing_extensions import override

logger = logging.getLogger("ComfyUI-miron")

tokenizer = None
try:    
    current_dir = os.path.dirname(os.path.realpath(__file__))
    tokenizer_path = os.path.join(current_dir, "assets", "tokenizer.json")
    if os.path.exists(tokenizer_path):
        tokenizer = Tokenizer.from_file(tokenizer_path)
    else:
        tokenizer = None
except Exception:
    tokenizer = None


class PromptLengthCalculator4(IO.ComfyNode):

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="PromptLengthCalculator4",
            search_aliases=["prompt", "length", "tokens"],
            display_name="Prompt Length Calculator v4",
            description="Displays prompt length in tokens.",
            category="utils/text",
            is_output_node=True,
            inputs=[
                IO.String.Input("text", multiline=True),
            ],
            outputs=[
                IO.Int.Output(display_name="token_count"),
                IO.String.Output(display_name="prompt"),
                IO.String.Output(display_name="summary"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    OUTPUT_NODE = True

    # noinspection method-overriding
    @classmethod
    def execute(cls, text: str) -> IO.NodeOutput:
        # 1. Подсчет символов (включая пробелы, знаки препинания и переносы)
        char_count = len(text)

        # 2. Подсчет слов
        # Регулярное выражение выделяет последовательности букв, цифр и апострофов
        words = re.findall(r"\b\w+(?:'\w+)?\b", text)
        word_count = len(words)

        # 3. Подсчет токенов
        if tokenizer:
            try:
                # tokens = self.tokenizer.encode(text)
                tokens = tokenizer.encode(text, add_special_tokens=True)
                token_count = len(tokens)
                logger.info(f'Насчитали токенов: {token_count}')
            except Exception:
                # Фолбэк на грубую оценку (1 токен ~ 4 символа для английского), если tiktoken дал сбой
                logger.error('Ошибка при подсчете токенов')
                token_count = max(1, int(char_count / 4))
        else:
            logger.error('Считаем без токенайзера')
            token_count = max(1, int(char_count / 4))

        summary = f'chars: {char_count} | words: {word_count} | tokens: {token_count}'

        # Доступ к unique_id прямо из self.hidden / cls.hidden
        # hasattr(self, "hidden") позволяет корректно прочитать self.hidden.unique_id, 
        # когда узел вызывается исполнителем ComfyUI, и не ломает код при изолированном юнит-тестировании экземпляра класса
        node_id = cls.hidden.unique_id

        if node_id is not None:
            PromptServer.instance.send_progress_text(summary, node_id=node_id)

        return IO.NodeOutput(token_count, text, summary)

# Регистрация узла в ComfyUI
class PromptLengthExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            PromptLengthCalculator4,
        ]

async def comfy_entrypoint() -> PromptLengthExtension:
    return PromptLengthExtension()

NODE_CLASS_MAPPINGS = {
    "PromptLengthCalculator4": PromptLengthCalculator4
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "PromptLengthCalculator4": "Prompt Length Calculator v4"
}