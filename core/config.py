import json
import os
from dataclasses import dataclass

@dataclass
class AppConfig:
    theme: str = "dark"
    language: str = "en"
    camera_index: int = 0
    recognition_threshold: float = 0.6
    auto_save: bool = True
    admin_password: str = "admin123"

class Config:
    def __init__(self, config_file="config.json"):
        self.config_file = config_file
        self.config = AppConfig()
        self.load_config()
    
    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                    for key, value in data.items():
                        setattr(self.config, key, value)
            except:
                pass
    
    def save_config(self):
        data = {k: v for k, v in self.config.__dict__.items() 
                if not k.startswith('_')}
        with open(self.config_file, 'w') as f:
            json.dump(data, f, indent=4)
    
    def get_theme(self) -> str:
        return self.config.theme
    
    def set_theme(self, theme: str):
        self.config.theme = theme
        self.save_config()