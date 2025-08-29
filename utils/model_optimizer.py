# -*- coding: utf-8 -*-
"""
模型优化器

实现模型量化、JIT编译等性能优化技术
"""

import torch
import logging
from typing import Dict, Any, Optional
from transformers import AutoModelForSeq2SeqLM
import time
import gc

class ModelOptimizer:
    """模型性能优化器
    
    提供模型量化、JIT编译、内存优化等功能
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化模型优化器
        
        Args:
            config: 优化配置字典
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # 检查设备可用性
        self.device = self._get_optimal_device()
        self.logger.info(f"Using device: {self.device}")
    
    def _get_optimal_device(self) -> torch.device:
        """获取最优计算设备
        
        Returns:
            最优的torch设备
        """
        if self.config.get('use_gpu', True) and torch.cuda.is_available():
            device = torch.device('cuda')
            self.logger.info(f"GPU available: {torch.cuda.get_device_name()}")
            self.logger.info(f"GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
        else:
            device = torch.device('cpu')
            self.logger.info("Using CPU for inference")
        
        return device
    
    def optimize_model(self, model: AutoModelForSeq2SeqLM) -> AutoModelForSeq2SeqLM:
        """优化模型性能
        
        Args:
            model: 原始模型
            
        Returns:
            优化后的模型
        """
        self.logger.info("Starting model optimization...")
        start_time = time.time()
        
        # 设置为评估模式
        model.eval()
        
        # 禁用梯度计算
        for param in model.parameters():
            param.requires_grad = False
        
        # 应用各种优化技术
        optimized_model = model
        
        # 1. 模型量化
        if self.config.get('quantization', False):
            optimized_model = self._quantize_model(optimized_model)
        
        # 2. 移动到最优设备
        optimized_model = optimized_model.to(self.device)
        
        # 3. JIT编译（可选，可能有兼容性问题）
        if self.config.get('jit_compile', False):
            try:
                optimized_model = self._jit_compile_model(optimized_model)
            except Exception as e:
                self.logger.warning(f"JIT compilation failed: {e}")
        
        # 4. 内存优化
        self._optimize_memory()
        
        optimization_time = time.time() - start_time
        self.logger.info(f"Model optimization completed in {optimization_time:.2f} seconds")
        
        return optimized_model
    
    def _quantize_model(self, model: AutoModelForSeq2SeqLM) -> AutoModelForSeq2SeqLM:
        """模型量化
        
        Args:
            model: 原始模型
            
        Returns:
            量化后的模型
        """
        self.logger.info("Applying model quantization...")
        
        try:
            # 动态量化
            quantized_model = torch.quantization.quantize_dynamic(
                model, 
                {torch.nn.Linear, torch.nn.Embedding}, 
                dtype=torch.qint8
            )
            
            self.logger.info("Model quantization successful")
            return quantized_model
            
        except Exception as e:
            self.logger.error(f"Quantization failed: {e}")
            return model
    
    def _jit_compile_model(self, model: AutoModelForSeq2SeqLM) -> torch.jit.ScriptModule:
        """JIT编译优化
        
        Args:
            model: 原始模型
            
        Returns:
            JIT编译后的模型
        """
        self.logger.info("Applying JIT compilation...")
        
        try:
            # 创建示例输入
            example_input_ids = torch.randint(0, 1000, (1, 10), dtype=torch.long).to(self.device)
            example_attention_mask = torch.ones(1, 10, dtype=torch.long).to(self.device)
            
            # 使用torch.jit.trace进行编译
            with torch.no_grad():
                traced_model = torch.jit.trace(
                    model,
                    (example_input_ids, example_attention_mask),
                    strict=False
                )
            
            # 优化traced模型
            traced_model = torch.jit.optimize_for_inference(traced_model)
            
            self.logger.info("JIT compilation successful")
            return traced_model
            
        except Exception as e:
            self.logger.error(f"JIT compilation failed: {e}")
            return model
    
    def _optimize_memory(self):
        """内存优化"""
        self.logger.info("Optimizing memory usage...")
        
        # 强制垃圾回收
        gc.collect()
        
        # 清理GPU缓存（如果使用GPU）
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            
            # 记录GPU内存使用情况
            memory_allocated = torch.cuda.memory_allocated() / 1e9
            memory_reserved = torch.cuda.memory_reserved() / 1e9
            
            self.logger.info(f"GPU memory allocated: {memory_allocated:.2f} GB")
            self.logger.info(f"GPU memory reserved: {memory_reserved:.2f} GB")
    
    def optimize_inference_settings(self, model: AutoModelForSeq2SeqLM) -> Dict[str, Any]:
        """优化推理设置
        
        Args:
            model: 模型实例
            
        Returns:
            优化的推理参数
        """
        inference_config = {
            'max_length': self.config.get('max_length', 512),
            'num_beams': self.config.get('num_beams', 4),
            'temperature': self.config.get('temperature', 1.0),
            'do_sample': self.config.get('do_sample', False),
            'early_stopping': True,
            'pad_token_id': model.config.pad_token_id,
            'eos_token_id': model.config.eos_token_id,
            'use_cache': True,  # 启用KV缓存
        }
        
        # 根据设备调整批处理大小
        if self.device.type == 'cuda':
            # GPU设备，可以使用较大的批处理
            inference_config['batch_size'] = self.config.get('batch_size', 4)
        else:
            # CPU设备，使用较小的批处理
            inference_config['batch_size'] = 1
        
        # 根据模型大小调整beam search参数
        model_params = sum(p.numel() for p in model.parameters())
        if model_params > 500_000_000:  # 大模型
            inference_config['num_beams'] = min(inference_config['num_beams'], 2)
        
        self.logger.info(f"Optimized inference config: {inference_config}")
        return inference_config
    
    def benchmark_model(self, model: AutoModelForSeq2SeqLM, tokenizer, test_texts: list) -> Dict[str, float]:
        """模型性能基准测试
        
        Args:
            model: 模型实例
            tokenizer: 分词器
            test_texts: 测试文本列表
            
        Returns:
            性能指标字典
        """
        self.logger.info("Running model benchmark...")
        
        inference_times = []
        memory_usage = []
        
        model.eval()
        with torch.no_grad():
            for text in test_texts[:10]:  # 限制测试数量
                start_time = time.time()
                
                # 记录内存使用（GPU）
                if torch.cuda.is_available():
                    torch.cuda.reset_peak_memory_stats()
                    start_memory = torch.cuda.memory_allocated()
                
                # 执行推理
                inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
                
                outputs = model.generate(
                    **inputs,
                    max_length=128,
                    num_beams=2,
                    early_stopping=True
                )
                
                # 计算推理时间
                inference_time = (time.time() - start_time) * 1000  # 转换为毫秒
                inference_times.append(inference_time)
                
                # 记录内存使用
                if torch.cuda.is_available():
                    peak_memory = torch.cuda.max_memory_allocated()
                    memory_usage.append((peak_memory - start_memory) / 1e6)  # MB
        
        # 计算统计指标
        avg_inference_time = sum(inference_times) / len(inference_times)
        max_inference_time = max(inference_times)
        min_inference_time = min(inference_times)
        
        avg_memory = sum(memory_usage) / len(memory_usage) if memory_usage else 0
        
        benchmark_results = {
            'avg_inference_time_ms': avg_inference_time,
            'max_inference_time_ms': max_inference_time,
            'min_inference_time_ms': min_inference_time,
            'avg_memory_usage_mb': avg_memory,
            'throughput_texts_per_second': 1000 / avg_inference_time if avg_inference_time > 0 else 0
        }
        
        self.logger.info(f"Benchmark results: {benchmark_results}")
        return benchmark_results
    
    def get_model_info(self, model: AutoModelForSeq2SeqLM) -> Dict[str, Any]:
        """获取模型信息
        
        Args:
            model: 模型实例
            
        Returns:
            模型信息字典
        """
        total_params = sum(p.numel() for p in model.parameters())
        trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
        
        model_info = {
            'total_parameters': total_params,
            'trainable_parameters': trainable_params,
            'model_size_mb': total_params * 4 / (1024 * 1024),  # 假设float32
            'device': str(next(model.parameters()).device),
            'dtype': str(next(model.parameters()).dtype),
            'is_quantized': hasattr(model, 'qconfig'),
            'is_jit_compiled': isinstance(model, torch.jit.ScriptModule)
        }
        
        return model_info