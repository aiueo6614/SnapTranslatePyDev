import json
import base64
import requests
from typing import Any, Dict, List
from PIL import Image
import io
from ..core.engine import BaseEngine, TaskType, EngineResponse
from ..utils import logger

class GeminiEngine(BaseEngine):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent?key={self.api_key}"

    def get_name(self) -> str:
        return "Gemini"

    def supported_tasks(self) -> List[TaskType]:
        return [TaskType.LLM_BOTH, TaskType.LLM_OCR, TaskType.LLM_TRANSLATE]

    def process(self, image: Image.Image, task_type: TaskType, options: Dict[str, Any]) -> EngineResponse:
        prompt = options.get("prompt", "OCR and translate.")
        
        try:
            payload = self._create_payload(image, prompt)
            logger.debug("Requesting Gemini...")
            
            response = requests.post(self.url, json=payload, timeout=30)
            if response.status_code != 200:
                return EngineResponse(text="", error=f"API {response.status_code}: {response.text[:100]}")

            return self._parse_response(response.json())
            
        except Exception as e:
            logger.debug(f"Process error: {e}")
            return EngineResponse(text="", error=str(e))

    def _create_payload(self, image: Image.Image, prompt: str) -> Dict[str, Any]:
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_b64 = base64.b64encode(buffered.getvalue()).decode()
        
        return {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": "image/png", "data": img_b64}}
                ]
            }],
            "generationConfig": {"response_mime_type": "application/json"}
        }

    def _parse_response(self, data: Dict[str, Any]) -> EngineResponse:
        try:
            # 正常系の最短ルート
            candidate = data['candidates'][0]
            text = candidate['content']['parts'][0]['text']
            logger.debug(f"Response text: {text}")
            
            # JSONパースを試みる
            try:
                res_json = json.loads(text)
                return EngineResponse(
                    text=res_json.get("original", ""),
                    translated_text=res_json.get("translated", ""),
                    raw_data=data
                )
            except json.JSONDecodeError:
                # パース失敗時は生のテキストを返す（デバッグ用）
                return EngineResponse(text="[PARSE_ERROR]", translated_text=text, raw_data=data)

        except (KeyError, IndexError):
            # エラー系の処理
            finish_reason = data.get('candidates', [{}])[0].get('finishReason', 'UNKNOWN')
            return EngineResponse(text="", error=f"No content (Reason: {finish_reason})")
