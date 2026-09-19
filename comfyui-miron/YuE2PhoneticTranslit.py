import re
from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override


class YuE2PhoneticTranslit(IO.ComfyNode):
    """Фонетическая транслитерация кириллицы для модели YuE2"""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="YuE2PhoneticTranslit",
            search_aliases=["yue2", "phonetic", "transliterate"],
            display_name="YuE2 Phonetic Transliteration",
            description="Transliterate Cyrillic for YuE2",
            category="utils",
            is_output_node=False,
            inputs=[
                IO.String.Input("text", multiline=True, dynamic_prompts=True),
                IO.Boolean.Input("soft_sign_as_i", default=True,
                                 label_on="Enable (t -> ti)", label_off="Disable (t -> t')"),
                IO.Boolean.Input("simplify_shch", default=False,
                                 label_on="SH (simpler)", label_off="SHCH (precise)")
            ],
            outputs=[
                IO.String.Output("transliterated_text"),
            ],
        )

    # noinspection method-overriding
    @classmethod
    def execute(cls,
                text: str = "",
                soft_sign_as_i = True,
                simplify_shch: bool = True) -> IO.NodeOutput:

        if not text:
            return IO.NodeOutput("")

        # Выбор режима для буквы Щ
        shch_repl = "sh" if simplify_shch else "shch"
        SHCH_repl = "Sh" if simplify_shch else "Shch"

        # Базовый словарь фиксированных сочетаний и специфичных букв
        # (обрабатываются в первую очередь)
        pre_rules = [
            ("Щ", SHCH_repl), ("щ", shch_repl),
            ("Ж", "Zh"), ("ж", "zh"),
            ("Ч", "Ch"), ("ч", "ch"),
            ("Ш", "Sh"), ("ш", "sh"),
            ("Х", "Kh"), ("х", "kh"),
            ("Ц", "Ts"), ("ц", "ts"),
            ("Ы", "Mui"), ("ы", "mui"),  # Фонетическая комбинация для звука [ы]
            ("Э", "Eh"),  ("э", "eh"),
        ]

        # Правила для йотованных гласных (Е, Ё, Ю, Я)
        # Если стоят в начале слова или после гласной -> Ye, Yo, Yu, Ya
        # В остальных случаях -> e, yo, yu, ya
        vowels = "аеёиоуыэюяАЕЁИОУЫЭЮЯaeyuioAEYUIO"

        def translit_word(match):
            word = match.group(0)
            res = []
            for i, char in enumerate(word):
                prev_char = word[i-1] if i > 0 else ""

                # Поведение для Ь / Ъ
                if char in "ьЬ":
                    if soft_sign_as_i:
                        res.append("i")
                    continue
                elif char in "ъЪ":
                    continue

                # Йотирование Е/Ё/Ю/Я
                if char in "еЕёЁюЮяЯ":
                    is_start_or_after_vowel = (i == 0) or (prev_char in vowels)

                    mapping = {
                        "е": "ye" if is_start_or_after_vowel else "e",
                        "Е": "Ye" if is_start_or_after_vowel else "E",
                        "ё": "yo" if is_start_or_after_vowel else "yo",
                        "Ё": "Yo" if is_start_or_after_vowel else "Yo",
                        "ю": "yu" if is_start_or_after_vowel else "yu",
                        "Ю": "Yu" if is_start_or_after_vowel else "Yu",
                        "я": "ya" if is_start_or_after_vowel else "ya",
                        "Я": "Ya" if is_start_or_after_vowel else "Ya",
                    }
                    res.append(mapping[char])
                    continue

                # Остальные базовые буквы
                simple_map = {
                    "а": "a", "А": "A", "б": "b", "Б": "B", "в": "v", "В": "V",
                    "г": "g", "Г": "G", "д": "d", "Д": "D", "з": "z", "З": "Z",
                    "и": "i", "И": "I", "й": "y", "Й": "Y", "к": "k", "К": "K",
                    "л": "l", "Л": "L", "м": "m", "М": "M", "н": "n", "Н": "N",
                    "о": "o", "О": "O", "п": "p", "П": "P", "р": "r", "Р": "R",
                    "с": "s", "С": "S", "т": "t", "Т": "T", "у": "u", "У": "U",
                    "ф": "f", "Ф": "F"
                }

                res.append(simple_map.get(char, char))

            return "".join(res)

        # 1. Применяем предварительные замены сработающих буквосочетаний (Щ, Ж, Ч, Х, Ц, Ы)
        processed_text = text
        for cyr, lat in pre_rules:
            processed_text = processed_text.replace(cyr, lat)

        # 2. Пословесно транслитерируем оставшиеся кириллические буквы с учетом контекста
        result_text = re.sub(r'[а-яА-ЯёЁеЕьЬъЪ]+', translit_word, processed_text)

        return IO.NodeOutput(result_text)


# Регистрация узла в ComfyUI
class YuE2PhoneticTranslitExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            YuE2PhoneticTranslit,
        ]

async def comfy_entrypoint() -> YuE2PhoneticTranslitExtension:
    return YuE2PhoneticTranslitExtension()


NODE_CLASS_MAPPINGS = {
    "YuE2PhoneticTranslit": YuE2PhoneticTranslit
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "YuE2PhoneticTranslit": "YuE2 Phonetic Transliteration"
}
