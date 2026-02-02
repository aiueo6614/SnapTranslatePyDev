from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QFormLayout, QTextEdit)
from ..utils.config_manager import ConfigManager

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.resize(500, 400)
        self.config = ConfigManager()
        
        self.layout = QVBoxLayout(self)
        self.form_layout = QFormLayout()
        
        self.gemini_key_edit = QLineEdit()
        self.gemini_key_edit.setEchoMode(QLineEdit.Password)
        self.gemini_key_edit.setText(self.config.get("gemini_api_key", ""))
        self.form_layout.addRow("Gemini API Key:", self.gemini_key_edit)
        
        self.prompt_edit = QTextEdit()
        self.prompt_edit.setPlainText(self.config.get("custom_prompt", ""))
        self.form_layout.addRow("Custom Prompt:", self.prompt_edit)
        
        self.layout.addLayout(self.form_layout)
        
        # Buttons
        self.button_box = QHBoxLayout()
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        
        self.button_box.addStretch()
        self.button_box.addWidget(self.save_btn)
        self.button_box.addWidget(self.cancel_btn)
        
        self.layout.addLayout(self.button_box)
        
        self.save_btn.clicked.connect(self.save_settings)
        self.cancel_btn.clicked.connect(self.reject)

    def save_settings(self):
        self.config.set("gemini_api_key", self.gemini_key_edit.text())
        self.config.set("custom_prompt", self.prompt_edit.toPlainText())
        self.accept()
