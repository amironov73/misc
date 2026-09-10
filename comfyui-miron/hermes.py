import json
import urllib.request
import urllib.error

class HermesAPINode:
    """
    Узел ComfyUI для отправки запросов к API Hermes Agent (localhost).
    Совместим со стандартными REST API и OpenAI-style API (/v1/chat/completions).
    """
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt": ("STRING", {
                    "multiline": True, 
                    "default": "Опиши детально идею для генерации изображения:"
                }),
                "endpoint_url": ("STRING", {
                    "default": "http://127.0.0.1:8080/v1/chat/completions"
                }),
                "model_name": ("STRING", {
                    "default": "hermes-agent"
                }),
                "system_prompt": ("STRING", {
                    "multiline": True,
                    "default": "You are a helpful assistant for Stable Diffusion/ComfyUI prompts."
                }),
                "temperature": ("FLOAT", {
                    "default": 0.7,
                    "min": 0.0,
                    "max": 2.0,
                    "step": 0.05
                }),
                "max_tokens": ("INT", {
                    "default": 512,
                    "min": 1,
                    "max": 8192,
                    "step": 1
                }),
            },
            "optional": {
                "api_key": ("STRING", {
                    "default": "not-needed"
                })
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("response_text",)
    FUNCTION = "send_request"
    CATEGORY = "Hermes Agent"

    def send_request(self, prompt, endpoint_url, model_name, system_prompt, temperature, max_tokens, api_key="not-needed"):
        # Формируем стандартный OpenAI-like JSON payload
        payload = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        data = json.dumps(payload).encode("utf-8")

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }

        req = urllib.request.Request(endpoint_url, data=data, headers=headers, method="POST")

        try:
            # Используем встроенный urllib, чтобы не требовать внешних библиотек (requests)
            with urllib.request.urlopen(req, timeout=120) as response:
                response_body = response.read().decode("utf-8")
                res_json = json.loads(response_body)

                # Парсинг ответа формата OpenAI API
                if "choices" in res_json and len(res_json["choices"]) > 0:
                    choice = res_json["choices"][0]
                    if "message" in choice and "content" in choice["message"]:
                        output_text = choice["message"]["content"]
                    else:
                        output_text = choice.get("text", str(res_json))
                # Запасной вариант, если API возвращает кастомное поле 'response' или 'output'
                elif "response" in res_json:
                    output_text = str(res_json["response"])
                elif "output" in res_json:
                    output_text = str(res_json["output"])
                else:
                    output_text = response_body

                return (output_text.strip(),)

        except urllib.error.HTTPError as e:
            error_msg = f"HTTP Error {e.code}: {e.reason}"
            print(f"[HermesAPINode] {error_msg}")
            return (f"Error: {error_msg}",)
        except urllib.error.URLError as e:
            error_msg = f"Failed to reach server: {e.reason}"
            print(f"[HermesAPINode] {error_msg}")
            return (f"Error: {error_msg}",)
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            print(f"[HermesAPINode] {error_msg}")
            return (f"Error: {error_msg}",)


# Регистрация ноды в ComfyUI
NODE_CLASS_MAPPINGS = {
    "HermesAPINode": HermesAPINode
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "HermesAPINode": "Hermes Agent REST API"
}
