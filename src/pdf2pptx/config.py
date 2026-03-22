"""
Configuration management for pdf2pptx-ultra.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class ConversionConfig:
    """Conversion settings."""
    dpi: int = 300
    enable_ai_chart: bool = False
    preserve_hyperlinks: bool = True
    

@dataclass
class FontConfig:
    """Font handling settings."""
    fallback_chain: list[str] = field(default_factory=lambda: [
        "Microsoft YaHei",
        "SimSun", 
        "Arial",
    ])
    embed_fonts: bool = False


@dataclass
class OutputConfig:
    """Output settings."""
    validate: bool = True
    generate_report: bool = True


@dataclass
class Config:
    """Main configuration class."""
    conversion: ConversionConfig = field(default_factory=ConversionConfig)
    fonts: FontConfig = field(default_factory=FontConfig)
    output: OutputConfig = field(default_factory=OutputConfig)

    @classmethod
    def from_yaml(cls, path: str | Path) -> "Config":
        """Load configuration from YAML file."""
        path = Path(path)
        if not path.exists():
            return cls()
        
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        
        config = cls()
        
        if "conversion" in data:
            config.conversion = ConversionConfig(**data["conversion"])
        if "fonts" in data:
            config.fonts = FontConfig(**data["fonts"])
        if "output" in data:
            config.output = OutputConfig(**data["output"])
        
        return config

    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        import os
        
        config = cls()
        
        # Override from environment
        if dpi := os.getenv("PDF2PPTX_DPI"):
            config.conversion.dpi = int(dpi)
        if os.getenv("PDF2PPTX_AI_CHART", "").lower() in ("1", "true", "yes"):
            config.conversion.enable_ai_chart = True
        if os.getenv("PDF2PPTX_PRESERVE_LINKS", "").lower() in ("0", "false", "no"):
            config.conversion.preserve_hyperlinks = False
            
        return config
