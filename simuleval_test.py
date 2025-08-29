#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用SimulEval进行真实翻译性能测试
"""

import os
import sys
import subprocess
import tempfile
from pathlib import Path

def create_test_data():
    """创建测试数据文件"""
    # 创建临时目录
    test_dir = tempfile.mkdtemp(prefix="simuleval_test_")
    
    # 测试用的中文句子
    zh_sentences = [
        "你好，世界！",
        "这是一个测试句子。",
        "机器翻译技术正在快速发展。",
        "人工智能改变了我们的生活。",
        "今天天气很好。",
        "我喜欢学习新的技术。",
        "计算机科学是一个有趣的领域。",
        "深度学习在许多任务中表现出色。",
        "自然语言处理是人工智能的重要分支。",
        "流式翻译可以提供实时的翻译服务。"
    ]
    
    # 对应的英文参考翻译
    en_references = [
        "Hello, world!",
        "This is a test sentence.",
        "Machine translation technology is developing rapidly.",
        "Artificial intelligence has changed our lives.",
        "The weather is nice today.",
        "I like learning new technologies.",
        "Computer science is an interesting field.",
        "Deep learning performs well in many tasks.",
        "Natural language processing is an important branch of artificial intelligence.",
        "Streaming translation can provide real-time translation services."
    ]
    
    # 写入源文件
    src_file = os.path.join(test_dir, "test.zh")
    with open(src_file, 'w', encoding='utf-8') as f:
        for sentence in zh_sentences:
            f.write(sentence + '\n')
    
    # 写入参考文件
    ref_file = os.path.join(test_dir, "test.en")
    with open(ref_file, 'w', encoding='utf-8') as f:
        for sentence in en_references:
            f.write(sentence + '\n')
    
    return test_dir, src_file, ref_file

def run_simuleval_test():
    """运行SimulEval测试"""
    print("🚀 开始SimulEval性能测试...")
    print("=" * 60)
    
    try:
        # 创建测试数据
        test_dir, src_file, ref_file = create_test_data()
        print(f"📁 测试目录: {test_dir}")
        print(f"📄 源文件: {src_file}")
        print(f"📄 参考文件: {ref_file}")
        
        # 检查my_agent.py是否存在
        agent_file = os.path.join("submit", "my_agent.py")
        if not os.path.exists(agent_file):
            print(f"❌ 找不到代理文件: {agent_file}")
            return
        
        print(f"\n🤖 使用代理: {agent_file}")
        
        # 构建SimulEval命令
        cmd = [
            "simuleval",
            "--agent", agent_file,
            "--source", src_file,
            "--target", ref_file,
            "--output", os.path.join(test_dir, "output"),
            "--scores",
            "--verbose"
        ]
        
        print(f"\n📋 执行命令: {' '.join(cmd)}")
        print("\n⏳ 正在运行测试...")
        
        # 运行SimulEval
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=os.getcwd()
        )
        
        print("\n" + "=" * 60)
        print("📊 SimulEval测试结果")
        print("=" * 60)
        
        if result.returncode == 0:
            print("✅ 测试成功完成！")
            print("\n📈 输出结果:")
            print(result.stdout)
            
            if result.stderr:
                print("\n⚠️ 警告信息:")
                print(result.stderr)
        else:
            print("❌ 测试失败！")
            print(f"\n错误代码: {result.returncode}")
            print(f"\n错误输出:")
            print(result.stderr)
            
            if result.stdout:
                print(f"\n标准输出:")
                print(result.stdout)
        
        # 清理临时文件
        import shutil
        shutil.rmtree(test_dir)
        print(f"\n🧹 已清理临时目录: {test_dir}")
        
    except FileNotFoundError:
        print("❌ 找不到simuleval命令！")
        print("请确保已安装simuleval包:")
        print("pip install simuleval")
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

def check_dependencies():
    """检查依赖"""
    print("🔍 检查依赖包...")
    
    try:
        import simuleval
        print("✅ simuleval 已安装")
        return True
    except ImportError:
        print("❌ simuleval 未安装")
        print("请运行: pip install simuleval")
        return False

def main():
    """主函数"""
    print("流式中英机器翻译系统 - SimulEval真实测试")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        return
    
    # 运行测试
    run_simuleval_test()
    
    print("\n✅ SimulEval测试完成！")

if __name__ == "__main__":
    main()