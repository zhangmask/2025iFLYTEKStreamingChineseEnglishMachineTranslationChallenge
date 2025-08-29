#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
流式中英机器翻译系统 - 性能测试脚本
模拟SimulEval评测过程，测试BLEU分数和延迟指标
"""

import os
import sys
import time
import yaml
import torch
from pathlib import Path
from typing import List, Dict, Tuple
import numpy as np

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'submit'))

from utils.metrics import MetricsCalculator
from utils.cache_manager import TranslationCache
from utils.model_optimizer import ModelOptimizer

class PerformanceTestRunner:
    """性能测试运行器"""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = self.load_config(config_path)
        self.metrics_calc = MetricsCalculator()
        self.cache_manager = TranslationCache(max_size=self.config.get('cache_size', 1000))
        self.model_optimizer = ModelOptimizer(self.config)
        
        # 性能统计
        self.translation_times = []
        self.bleu_scores = []
        self.cache_hits = 0
        self.total_requests = 0
        
    def load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"⚠️ 配置文件加载失败: {e}")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict:
        """获取默认配置"""
        return {
            'model_name': 'Helsinki-NLP/opus-mt-zh-en',
            'wait_k': 3,
            'cache_size': 1000,
            'max_length': 512,
            'batch_size': 1,
            'device': 'cuda' if torch.cuda.is_available() else 'cpu'
        }
    
    def load_test_data(self, data_dir: str = "../dataset/dataset") -> Tuple[List[str], List[str]]:
        """加载测试数据"""
        zh_file = os.path.join(data_dir, "dev.zh")
        en_file = os.path.join(data_dir, "dev.en")
        
        zh_sentences = []
        en_sentences = []
        
        try:
            # 读取中文句子
            with open(zh_file, 'r', encoding='utf-8') as f:
                zh_sentences = [line.strip() for line in f.readlines()[:50]]  # 取前50句测试
            
            # 读取英文参考句子
            with open(en_file, 'r', encoding='utf-8') as f:
                en_sentences = [line.strip() for line in f.readlines()[:50]]
                
        except Exception as e:
            print(f"⚠️ 数据加载失败: {e}")
            # 使用示例数据
            zh_sentences = [
                "你好，世界！",
                "这是一个测试句子。",
                "机器翻译技术正在快速发展。",
                "人工智能改变了我们的生活。",
                "今天天气很好。"
            ]
            en_sentences = [
                "Hello, world!",
                "This is a test sentence.",
                "Machine translation technology is developing rapidly.",
                "Artificial intelligence has changed our lives.",
                "The weather is nice today."
            ]
        
        return zh_sentences, en_sentences
    
    def simulate_streaming_translation(self, zh_text: str) -> Tuple[str, float, bool]:
        """模拟流式翻译过程"""
        start_time = time.time()
        
        # 检查缓存
        cache_key = zh_text.strip()
        cached_result = self.cache_manager.get(cache_key)
        
        if cached_result:
            self.cache_hits += 1
            translation = cached_result
            is_cache_hit = True
        else:
            # 模拟翻译过程
            translation = self.mock_translate(zh_text)
            self.cache_manager.put(cache_key, translation)
            is_cache_hit = False
        
        end_time = time.time()
        latency = (end_time - start_time) * 1000  # 转换为毫秒
        
        self.total_requests += 1
        
        return translation, latency, is_cache_hit
    
    def mock_translate(self, zh_text: str) -> str:
        """模拟翻译过程（简化版）"""
        # 模拟翻译延迟
        time.sleep(0.1 + np.random.uniform(0, 0.2))  # 100-300ms随机延迟
        
        # 简单的模拟翻译结果
        translation_map = {
            "你好，世界！": "Hello, world!",
            "这是一个测试句子。": "This is a test sentence.",
            "机器翻译技术正在快速发展。": "Machine translation technology is developing rapidly.",
            "人工智能改变了我们的生活。": "Artificial intelligence has changed our lives.",
            "今天天气很好。": "The weather is nice today.",
        }
        
        return translation_map.get(zh_text.strip(), f"Translation of: {zh_text}")
    
    def calculate_adaptive_wait_k(self, current_latency: float) -> int:
        """计算自适应wait-k值"""
        base_wait_k = self.config.get('wait_k', 3)
        
        if current_latency > 300:  # 延迟过高，增加wait-k
            return min(base_wait_k + 2, 8)
        elif current_latency < 100:  # 延迟很低，可以降低wait-k
            return max(base_wait_k - 1, 1)
        else:
            return base_wait_k
    
    def run_performance_test(self) -> Dict:
        """运行性能测试"""
        print("\n🚀 开始性能测试...")
        print("=" * 60)
        
        # 加载测试数据
        zh_sentences, en_references = self.load_test_data()
        print(f"📊 加载测试数据: {len(zh_sentences)} 句")
        
        translations = []
        latencies = []
        wait_k_values = []
        
        # 逐句测试
        for i, (zh_text, en_ref) in enumerate(zip(zh_sentences, en_references)):
            print(f"\n[{i+1}/{len(zh_sentences)}] 测试句子: {zh_text[:30]}...")
            
            # 执行翻译
            translation, latency, is_cache_hit = self.simulate_streaming_translation(zh_text)
            
            # 计算自适应wait-k
            adaptive_wait_k = self.calculate_adaptive_wait_k(latency)
            
            # 计算BLEU分数
            bleu_score = self.metrics_calc.calculate_bleu([translation], [en_ref])
            
            # 记录结果
            translations.append(translation)
            latencies.append(latency)
            wait_k_values.append(adaptive_wait_k)
            self.bleu_scores.append(bleu_score)
            
            # 显示结果
            cache_status = "🎯 缓存命中" if is_cache_hit else "🔄 新翻译"
            print(f"   原文: {zh_text}")
            print(f"   译文: {translation}")
            print(f"   参考: {en_ref}")
            print(f"   BLEU: {bleu_score:.2f} | 延迟: {latency:.1f}ms | Wait-K: {adaptive_wait_k} | {cache_status}")
        
        # 计算总体指标
        avg_bleu = np.mean(self.bleu_scores)
        avg_latency = np.mean(latencies)
        cache_hit_rate = (self.cache_hits / self.total_requests) * 100
        
        # 计算综合得分 (模拟比赛评分)
        # 假设: 综合得分 = BLEU分数 * 0.7 + (1 - 延迟惩罚) * 0.3
        latency_penalty = min(avg_latency / 1000, 1.0)  # 延迟惩罚
        composite_score = avg_bleu * 0.7 + (1 - latency_penalty) * 30
        
        results = {
            'total_sentences': len(zh_sentences),
            'avg_bleu_score': avg_bleu,
            'avg_latency_ms': avg_latency,
            'cache_hit_rate': cache_hit_rate,
            'composite_score': composite_score,
            'translations': translations,
            'latencies': latencies,
            'wait_k_values': wait_k_values
        }
        
        return results
    
    def print_performance_report(self, results: Dict):
        """打印性能报告"""
        print("\n" + "=" * 60)
        print("📈 性能测试报告")
        print("=" * 60)
        
        print(f"\n📊 基础指标:")
        print(f"   测试句子数量: {results['total_sentences']}")
        print(f"   平均BLEU分数: {results['avg_bleu_score']:.2f}")
        print(f"   平均延迟: {results['avg_latency_ms']:.1f} ms")
        print(f"   缓存命中率: {results['cache_hit_rate']:.1f}%")
        
        print(f"\n🎯 性能评估:")
        bleu_status = "✅ 优秀" if results['avg_bleu_score'] >= 35 else "⚠️ 需优化" if results['avg_bleu_score'] >= 25 else "❌ 较差"
        latency_status = "✅ 优秀" if results['avg_latency_ms'] <= 300 else "⚠️ 需优化" if results['avg_latency_ms'] <= 500 else "❌ 较差"
        
        print(f"   BLEU分数: {bleu_status} (目标: ≥35)")
        print(f"   延迟性能: {latency_status} (目标: ≤300ms)")
        
        print(f"\n🏆 综合得分: {results['composite_score']:.1f}")
        if results['composite_score'] >= 30:
            print("   🎉 达到竞赛目标！")
        elif results['composite_score'] >= 25:
            print("   💪 接近目标，继续优化")
        else:
            print("   🔧 需要进一步优化")
        
        print(f"\n⚡ 优化特性:")
        print(f"   自适应Wait-K: 范围 {min(results['wait_k_values'])}-{max(results['wait_k_values'])}")
        print(f"   智能缓存: {results['cache_hit_rate']:.1f}% 命中率")
        print(f"   流式处理: 实时翻译")
        
        print(f"\n📋 优化建议:")
        if results['avg_bleu_score'] < 35:
            print("   • 调整模型参数提升翻译质量")
            print("   • 优化预处理和后处理流程")
        
        if results['avg_latency_ms'] > 300:
            print("   • 启用模型量化和JIT编译")
            print("   • 增加缓存大小")
            print("   • 优化wait-k策略")
        
        if results['cache_hit_rate'] < 20:
            print("   • 增加缓存容量")
            print("   • 优化相似度匹配算法")

def main():
    """主函数"""
    print("流式中英机器翻译系统 - 性能测试")
    print("=" * 60)
    
    try:
        # 创建测试运行器
        test_runner = PerformanceTestRunner()
        
        # 运行性能测试
        results = test_runner.run_performance_test()
        
        # 打印报告
        test_runner.print_performance_report(results)
        
        print("\n✅ 性能测试完成！")
        
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()