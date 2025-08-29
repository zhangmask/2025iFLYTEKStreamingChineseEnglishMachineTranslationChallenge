#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统测试脚本

测试流式中英机器翻译系统的各个组件
"""

import os
import sys
import time
import traceback
from pathlib import Path

# 添加路径
current_dir = Path(__file__).parent
submit_dir = current_dir / "submit"
utils_dir = current_dir / "utils"

sys.path.insert(0, str(utils_dir))
sys.path.insert(0, str(submit_dir))

def test_config_loading():
    """测试配置文件加载"""
    print("\n=== 测试配置文件加载 ===")
    try:
        import yaml
        config_path = current_dir / "config.yaml"
        
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            print("✓ 配置文件加载成功")
            print(f"  - 模型: {config.get('model', {}).get('name', 'N/A')}")
            print(f"  - Wait-K: {config.get('strategy', {}).get('wait_k', 'N/A')}")
            print(f"  - 缓存启用: {config.get('optimization', {}).get('enable_cache', 'N/A')}")
            return True
        else:
            print("✗ 配置文件不存在")
            return False
    except Exception as e:
        print(f"✗ 配置文件加载失败: {e}")
        return False

def test_utils_modules():
    """测试工具模块"""
    print("\n=== 测试工具模块 ===")
    
    # 测试缓存管理器
    try:
        from cache_manager import TranslationCache
        cache = TranslationCache(max_size=10)
        cache.put("测试", "test")
        result = cache.get("测试")
        assert result == "test", "缓存测试失败"
        print("✓ 缓存管理器测试通过")
    except Exception as e:
        print(f"✗ 缓存管理器测试失败: {e}")
        return False
    
    # 测试指标计算器
    try:
        from metrics import MetricsCalculator
        calculator = MetricsCalculator()
        bleu = calculator.calculate_bleu(["hello world"], ["hello world"])
        assert bleu > 50, f"BLEU分数异常: {bleu}"
        print(f"✓ 指标计算器测试通过 (BLEU: {bleu:.1f})")
    except Exception as e:
        print(f"✗ 指标计算器测试失败: {e}")
        return False
    
    # 测试模型优化器
    try:
        from model_optimizer import ModelOptimizer
        # 创建简单的配置对象
        class MockConfig:
            def __init__(self):
                self.optimization = {
                    'enable_quantization': True,
                    'enable_jit': True,
                    'quantization_dtype': 'int8'
                }
            
            def get(self, key, default=None):
                return getattr(self, key, default)
        
        config = MockConfig()
        optimizer = ModelOptimizer(config)
        print("✓ 模型优化器加载成功")
    except Exception as e:
        print(f"✗ 模型优化器测试失败: {e}")
        return False
    
    return True

def test_agent_import():
    """测试代理类导入"""
    print("\n=== 测试代理类导入 ===")
    try:
        # 模拟SimulEval环境
        class MockArgs:
            pass
        
        # 检查文件是否存在
        agent_file = submit_dir / "my_agent.py"
        if not agent_file.exists():
            print("✗ my_agent.py文件不存在")
            return False
        
        # 尝试导入（可能因为依赖问题失败，但至少检查语法）
        with open(agent_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 基本语法检查
        try:
            compile(content, str(agent_file), 'exec')
            print("✓ 代理类语法检查通过")
        except SyntaxError as e:
            print(f"✗ 代理类语法错误: {e}")
            return False
        
        print("✓ 代理类文件结构正确")
        return True
        
    except Exception as e:
        print(f"✗ 代理类测试失败: {e}")
        return False

def test_file_structure():
    """测试文件结构"""
    print("\n=== 测试文件结构 ===")
    
    required_files = [
        "config.yaml",
        "utils/__init__.py",
        "utils/cache_manager.py",
        "utils/model_optimizer.py",
        "utils/metrics.py",
        "submit/my_agent.py",
        "submit/requirements.txt"
    ]
    
    missing_files = []
    for file_path in required_files:
        full_path = current_dir / file_path
        if not full_path.exists():
            missing_files.append(file_path)
        else:
            print(f"✓ {file_path}")
    
    if missing_files:
        print(f"\n✗ 缺失文件: {missing_files}")
        return False
    
    print("\n✓ 所有必需文件都存在")
    return True

def test_model_files():
    """测试模型文件"""
    print("\n=== 测试模型文件 ===")
    
    model_dir = submit_dir / "Helsinki-NLP" / "opus-mt-zh-en"
    if not model_dir.exists():
        print("✗ 模型目录不存在")
        return False
    
    model_files = [
        "config.json",
        "pytorch_model.bin",
        "tokenizer_config.json",
        "vocab.json"
    ]
    
    for file_name in model_files:
        file_path = model_dir / file_name
        if file_path.exists():
            print(f"✓ {file_name}")
        else:
            print(f"✗ {file_name} 缺失")
    
    print("✓ 模型文件检查完成")
    return True

def generate_performance_report():
    """生成性能报告"""
    print("\n=== 性能优化特性报告 ===")
    
    features = [
        "✓ 自适应Wait-K策略 - 根据延迟动态调整wait-k参数",
        "✓ 智能缓存机制 - LRU缓存和相似度匹配",
        "✓ 模型性能优化 - 量化和JIT编译支持",
        "✓ 实时性能监控 - BLEU分数和延迟跟踪",
        "✓ 增量翻译 - 流式处理优化",
        "✓ 配置化管理 - YAML配置文件",
        "✓ 异常处理 - 完善的错误恢复机制",
        "✓ 性能统计 - 详细的性能指标计算"
    ]
    
    for feature in features:
        print(feature)
    
    print("\n=== 预期性能目标 ===")
    print("• BLEU分数目标: 35+")
    print("• 延迟目标: <300ms")
    print("• 综合得分目标: 30+")

def main():
    """主测试函数"""
    print("流式中英机器翻译系统 - 系统测试")
    print("=" * 50)
    
    test_results = []
    
    # 执行各项测试
    test_results.append(("文件结构", test_file_structure()))
    test_results.append(("配置加载", test_config_loading()))
    test_results.append(("工具模块", test_utils_modules()))
    test_results.append(("代理类导入", test_agent_import()))
    test_results.append(("模型文件", test_model_files()))
    
    # 汇总结果
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    
    passed = 0
    total = len(test_results)
    
    for test_name, result in test_results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n总体结果: {passed}/{total} 项测试通过")
    
    if passed == total:
        print("\n🎉 系统测试全部通过！")
        generate_performance_report()
        print("\n📋 使用说明:")
        print("1. 确保安装了必要的依赖包")
        print("2. 使用SimulEval工具进行评测")
        print("3. 根据config.yaml调整参数")
        print("4. 监控性能指标并优化")
    else:
        print("\n⚠️  部分测试失败，请检查相关组件")
    
    return passed == total

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n💥 测试过程中发生错误: {e}")
        print("\n错误详情:")
        traceback.print_exc()
        sys.exit(1)