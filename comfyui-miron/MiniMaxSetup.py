import logging
from comfy_api.latest import ComfyExtension, IO
from typing_extensions import override
# noinspection package-requirements
from server import PromptServer

logger = logging.getLogger("ComfyUI-miron")


def fit_to_multiple(value: int, multiple: int = 32) -> int:
    """
    Подгоняет значение к ближайшему большему числу, кратному multiple.

    Примеры:
     100 → 128 (при multiple=32)
     128 → 128 (уже кратно)
     33 → 64
    """
    return ((value + multiple - 1) // multiple) * multiple


def fit_length_to_17n5(value: int) -> int:
    """
    Подгоняет число под последовательность: 5, 22, 39, 56, 73...
    Формула: max(5, v) + (5 - max(5, v) % 17) % 17.

    Примеры:
     5 → 5
     100 → 107
     240 → 243
    """
    v = max(5, int(value))
    return v + (5 - v % 17) % 17


PRESET_LIST = [
    # 1:1 Квадрат
    "512×512 (1:1)",
    "576×576 (1:1)",
    "640×640 (1:1)",
    "704×704 (1:1)",
    "768×768 (1:1)",
    "832×832 (1:1)",
    "896×896 (1:1)",
    "960×960 (1:1)",
    "1024×1024 (1:1)",
    "1280×1280 (1:1)",
    # 3:2 Фото
    "480×320 (3:2)",
    "576×384 (3:2)",
    "672×448 (3:2)",
    "768×512 (3:2)",
    "864×576 (3:2)",
    "960×640 (3:2)",
    "1056×704 (3:2)",
    "1152×768 (3:2)",
    "1248×832 (3:2)",
    "1536×1024 (3:2)",
    # 4:3 Стандарт
    "512×384 (4:3)",
    "640×480 (4:3)",
    "768×576 (4:3)",
    "896×672 (4:3)",
    "1024×768 (4:3)",
    "1152×864 (4:3)",
    "1280×960 (4:3)",
    "1408×1056 (4:3)",
    "1536×1152 (4:3)",
    "2048×1536 (4:3)",
    # 16:9 Кино/ТВ
    "512×288 (16:9)",
    "640×352 (16:9)",
    "768×448 (16:9)",
    "896×512 (16:9)",
    "1024×576 (16:9)",
    "1152×640 (16:9)",
    "1280×704 (16:9)",
    "1536×864 (16:9)",
    "1920×1088 (16:9)",
    "2048×1152 (16:9)",
]

PRESET_MAP = {
    "512×512 (1:1)": (512, 512),
    "576×576 (1:1)": (576, 576),
    "640×640 (1:1)": (640, 640),
    "704×704 (1:1)": (704, 704),
    "768×768 (1:1)": (768, 768),
    "832×832 (1:1)": (832, 832),
    "896×896 (1:1)": (896, 896),
    "960×960 (1:1)": (960, 960),
    "1024×1024 (1:1)": (1024, 1024),
    "1280×1280 (1:1)": (1280, 1280),
    "480×320 (3:2)": (480, 320),
    "576×384 (3:2)": (576, 384),
    "672×448 (3:2)": (672, 448),
    "768×512 (3:2)": (768, 512),
    "864×576 (3:2)": (864, 576),
    "960×640 (3:2)": (960, 640),
    "1056×704 (3:2)": (1056, 704),
    "1152×768 (3:2)": (1152, 768),
    "1248×832 (3:2)": (1248, 832),
    "1536×1024 (3:2)": (1536, 1024),
    "512×384 (4:3)": (512, 384),
    "640×480 (4:3)": (640, 480),
    "768×576 (4:3)": (768, 576),
    "896×672 (4:3)": (896, 672),
    "1024×768 (4:3)": (1024, 768),
    "1152×864 (4:3)": (1152, 864),
    "1280×960 (4:3)": (1280, 960),
    "1408×1056 (4:3)": (1408, 1056),
    "1536×1152 (4:3)": (1536, 1152),
    "2048×1536 (4:3)": (2048, 1536),
    "512×288 (16:9)": (512, 288),
    "640×352 (16:9)": (640, 352),
    "768×448 (16:9)": (768, 448),
    "896×512 (16:9)": (896, 512),
    "1024×576 (16:9)": (1024, 576),
    "1152×640 (16:9)": (1152, 640),
    "1280×704 (16:9)": (1280, 704),
    "1536×864 (16:9)": (1536, 864),
    "1920×1088 (16:9)": (1920, 1088),
    "2048×1152 (16:9)": (2048, 1152),
}


class MiniMaxArea(IO.ComfyNode):
    """Размер кадра MiniMax H3 в пикселах."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MiniMaxArea",
            search_aliases=["MinMax", "H3", "area"],
            display_name="MiniMax H3 Area",
            description="Frame area for MiniMax H3",
            category="utils",
            is_output_node=False,
            inputs=[
                IO.Combo.Input("preset", options=PRESET_LIST, default="768×512 (3:2)"),
                IO.Boolean.Input("invert", default=False),
            ],
            outputs=[
                IO.Int.Output("width"),
                IO.Int.Output("height"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    # noinspection method-overriding
    @classmethod
    def execute(cls, preset: str, invert: bool) -> IO.NodeOutput:

        # ================================================================
        # 1. Ширина и высота кадра
        # ================================================================
        w, h = PRESET_MAP[preset]
        if invert:
            w, h = h, w
        width = fit_to_multiple(w, 32)
        height = fit_to_multiple(h, 32)

        return IO.NodeOutput(width, height)


class MiniMaxLength(IO.ComfyNode):
    """Вычисление длины видео MiniMax H3 в кадрах."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MiniMaxLength",
            search_aliases=["MinMax", "H3", "length"],
            display_name="MiniMax H3 Length",
            description="Calculate video length for MiniMax H3",
            category="utils",
            is_output_node=False,
            inputs=[
                IO.Int.Input("seconds", default=6, min=1, max=30),
            ],
            outputs=[
                IO.Int.Output("seconds"),
                IO.Int.Output("frame_count"),
                IO.Int.Output("fps_int"),
                IO.Float.Output("fps_float"),
            ],
            hidden=[IO.Hidden.unique_id],
        )

    # noinspection method-overriding,unresolved-references
    @classmethod
    def execute(cls, seconds: int) -> IO.NodeOutput:

        # ================================================================
        # 1. Частота кадров (FPS) — у H3 всегда 24
        # ================================================================
        fps_int = 24
        fps_float = 24.0

        # ================================================================
        # 2. Количество кадров
        # ================================================================
        frames = fit_length_to_17n5(round(seconds * 24))
        frames = max(5, frames)

        summary = f'frames: {frames}'
        node_id = cls.hidden.unique_id

        if node_id is not None:
            PromptServer.instance.send_progress_text(summary, node_id=node_id)

        return IO.NodeOutput(seconds, frames, fps_int, fps_float)


class MiniMaxSetup(IO.ComfyNode):
    """Первоначальная настройка MiniMax H3."""

    @classmethod
    def define_schema(cls):
        return IO.Schema(
            node_id="MiniMaxSetup",
            search_aliases=["MinMax", "H3", "setup"],
            display_name="MiniMax H3 Setup",
            description="Setup for MiniMax H3",
            category="utils",
            is_output_node=False,
            inputs=[
                IO.Int.Input("seconds", default=6, min=1, max=30),
                IO.Combo.Input("preset", options=PRESET_LIST, default="768×512 (3:2)"),
                IO.Boolean.Input("invert", default=False),
            ],
            outputs=[
                IO.Int.Output("seconds"),
                IO.Int.Output("frame_count"),
                IO.Int.Output("fps_int"),
                IO.Float.Output("fps_float"),
                IO.Int.Output("width"),
                IO.Int.Output("height"),
            ],
        )

    # noinspection method-overriding,unresolved-references
    @classmethod
    def execute(cls, seconds: int, preset: str, invert: bool) -> IO.NodeOutput:

        # ================================================================
        # 1. Ширина и высота кадра
        # ================================================================
        w, h = PRESET_MAP[preset]
        if invert:
            w, h = h, w
        width = fit_to_multiple(w, 32)
        height = fit_to_multiple(h, 32)

        # ================================================================
        # 2. Частота кадров (FPS) — у H3 всегда 24
        # ================================================================
        fps_int = 24
        fps_float = 24.0

        # ================================================================
        # 3. Количество кадров
        # ================================================================
        frames = fit_length_to_17n5(round(seconds * 24))
        frames = max(5, frames)

        summary = f'frames: {frames}'
        node_id = cls.hidden.unique_id

        if node_id is not None:
            PromptServer.instance.send_progress_text(summary, node_id=node_id)

        return IO.NodeOutput(seconds, frames, fps_int, fps_float, width, height)


# Регистрация узлов в ComfyUI
class MiniMaxSetupExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[IO.ComfyNode]]:
        return [
            MiniMaxLength,
            MiniMaxSetup,
        ]

async def comfy_entrypoint() -> MiniMaxSetupExtension:
    return MiniMaxSetupExtension()

NODE_CLASS_MAPPINGS = {
    "MiniMaxArea": MiniMaxArea,
    "MiniMaxLength": MiniMaxLength,
    "MiniMaxSetup": MiniMaxSetup,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MiniMaxArea": "MiniMax H3 Area",
    "MiniMaxLength": "MiniMax H3 Length",
    "MiniMaxSetup": "MiniMax H3 Setup",
}
