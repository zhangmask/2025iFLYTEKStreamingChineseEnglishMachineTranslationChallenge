# -*- coding: utf-8 -*-
"""
流式中英机器翻译挑战赛 - 工具模块

本模块包含翻译系统的核心工具组件：
- cache_manager: 翻译缓存管理
- model_optimizer: 模型性能优化
- metrics: 性能指标计算
"""

from .cache_manager import TranslationCache
from .model_optimizer import ModelOptimizer
from .metrics import MetricsCalculator

__version__ = "1.0.0"
__author__ = "Translation Challenge Team"

__all__ = [
    "TranslationCache",
    "ModelOptimizer", 
    "MetricsCalculator"
]