import importlib
import logging

logger = logging.getLogger("ComfyUI-miron")
logger.info('[MIRON] init')

NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

# Main nodes for all users
NODE_MODULES = [
    ".CircuitBreaker",
    ".hermes",
    ".ImageBus",
    ".IntegerConstantNode",
    ".MiniMax-H3-Bus",
    ".MiniMaxSetup",
    ".MironBus",
    ".NoneNode",
    ".prompt_length_calculator2",
    ".prompt_length_calculator3",
    ".prompt_length_calculator4",
    ".PromptFileLoader",
    ".TextPromptCleaner",
    ".TypeEraser",
    ".ValueFreezer",
    ".YuE2PhoneticTranslit",
]

def load_nodes(name: str):
    global NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

    module = importlib.import_module(name, package=__name__)
    logger.info(f'[MIRON] Загрузили модуль: {module_name}')

    NODE_CLASS_MAPPINGS = {
        **NODE_CLASS_MAPPINGS,
        **module.NODE_CLASS_MAPPINGS,
    }
    NODE_DISPLAY_NAME_MAPPINGS = {
        **NODE_DISPLAY_NAME_MAPPINGS,
        **module.NODE_DISPLAY_NAME_MAPPINGS,
    }


for module_name in NODE_MODULES:
    load_nodes(module_name)

# Указываем ComfyUI путь к папке с JS-скриптами относительно текущего файла
WEB_DIRECTORY = "./js"