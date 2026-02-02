from abc import ABC, abstractmethod
from enum import Enum, auto
from typing import Any, Dict, Optional, Protocol
from PIL import Image

class TaskType(Enum):
    LLM_BOTH = auto()      # OCR + Translation in one prompt
    LLM_OCR = auto()       # OCR only using LLM
    LLM_TRANSLATE = auto() # Translation only using LLM
    GENERIC_OCR = auto()   # Traditional OCR (Tesseract, etc.)
    GENERIC_TRANSLATE = auto() # Traditional Translation (DeepL, etc.)

class EngineResponse:
    def __init__(self, 
                 text: str, 
                 translated_text: Optional[str] = None, 
                 raw_data: Any = None,
                 error: Optional[str] = None):
        self.text = text
        self.translated_text = translated_text
        self.raw_data = raw_data
        self.error = error
        self.success = error is None

class BaseEngine(ABC):
    @abstractmethod
    def get_name(self) -> str:
        """Returns the engine name."""
        pass

    @abstractmethod
    def supported_tasks(self) -> list[TaskType]:
        """Returns types of tasks this engine can handle."""
        pass

    @abstractmethod
    def process(self, image: Image.Image, task_type: TaskType, options: Dict[str, Any]) -> EngineResponse:
        """Process the image or text based on the task type."""
        pass
