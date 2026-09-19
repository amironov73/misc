from tokenizers import Tokenizer
import os
import re
import logging

logger = logging.getLogger("ComfyUI-miron")

class PromptLengthCalculator3:
    def __init__(self):
        try:
           current_dir = os.path.dirname(os.path.realpath(__file__))
           tokenizer_path = os.path.join(current_dir, "assets", "tokenizer.json")
           if os.path.exists(tokenizer_path):
               self.tokenizer = Tokenizer.from_file(tokenizer_path)
           else:
               self.tokenizer = None
        except Exception:
            self.tokenizer = None

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"multiline": True, "dynamicPrompts": False}),
            }
        }

    # Возвращаем три целочисленных значения длины
    RETURN_TYPES = ("INT", "STRING", "STRING")
    RETURN_NAMES = ("token_count", "prompt", "summary")
    OUTPUT_NODE = True
    
    FUNCTION = "calculate_length"
    CATEGORY = "utils/text"

    def calculate_length(self, text: str):
        # 1. Подсчет символов (включая пробелы, знаки препинания и переносы)
        char_count = len(text)

        # 2. Подсчет слов
        # Регулярное выражение выделяет последовательности букв, цифр и апострофов
        words = re.findall(r"\b\w+(?:'\w+)?\b", text)
        word_count = len(words)

        # 3. Подсчет токенов
        if self.tokenizer:
            try:
                # tokens = self.tokenizer.encode(text)
                tokens = self.tokenizer.encode(text, add_special_tokens=True)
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

        #  Важно: через ключ "ui" мы отправляем словарь с данными на фронтенд
        return {
            "ui": {
                "stats": [token_count, text, summary]
            },
            "result": (token_count, text, summary)
        }

# Регистрация узла в ComfyUI
NODE_CLASS_MAPPINGS = {
    "PromptLengthCalculator3": PromptLengthCalculator3
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "PromptLengthCalculator3": "Prompt Length Calculator v3"
}