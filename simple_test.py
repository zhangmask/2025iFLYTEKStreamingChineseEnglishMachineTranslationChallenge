#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的翻译系统测试脚本
直接使用原始my_agent.py进行测试
"""

import os
import sys
import time
import tempfile
import subprocess
from pathlib import Path

def create_test_data():
    """创建测试数据"""
    # 使用现有的训练数据作为测试数据
    zh_file = "../dataset/dataset/train.zh"
    en_file = "../dataset/dataset/train.en"
    
    if not os.path.exists(zh_file) or not os.path.exists(en_file):
        print("❌ 找不到训练数据文件")
        return None, None
    
    # 读取前10行作为测试数据
    with open(zh_file, 'r', encoding='utf-8') as f:
        zh_lines = f.readlines()[:10]
    
    with open(en_file, 'r', encoding='utf-8') as f:
        en_lines = f.readlines()[:10]
    
    return zh_lines, en_lines

def run_original_agent_test():
    """运行原始代理测试"""
    print("🚀 开始简化测试...")
    
    # 创建测试数据
    zh_lines, en_lines = create_test_data()
    if not zh_lines:
        return
    
    print(f"📊 测试数据: {len(zh_lines)} 句")
    
    # 创建临时目录
    with tempfile.TemporaryDirectory() as temp_dir:
        # 创建测试文件
        zh_test_file = os.path.join(temp_dir, "test.zh")
        en_test_file = os.path.join(temp_dir, "test.en")
        
        with open(zh_test_file, 'w', encoding='utf-8') as f:
            f.writelines(zh_lines)
        
        with open(en_test_file, 'w', encoding='utf-8') as f:
            f.writelines(en_lines)
        
        print(f"📁 临时测试文件: {temp_dir}")
        
        # 构建simuleval命令
        cmd = [
            "simuleval",
            "--agent", "submit/my_agent.py",
            "--source", zh_test_file,
            "--target", en_test_file,
            "--output", os.path.join(temp_dir, "output"),
            "--waitk", "3"
        ]
        
        print(f"🔧 执行命令: {' '.join(cmd)}")
        
        try:
            # 运行simuleval
            start_time = time.time()
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5分钟超时
                cwd=os.getcwd()
            )
            end_time = time.time()
            
            print(f"⏱️ 执行时间: {end_time - start_time:.2f} 秒")
            
            if result.returncode == 0:
                print("✅ SimulEval执行成功!")
                print("📈 输出结果:")
                print(result.stdout)
                
                # 解析结果
                parse_simuleval_output(result.stdout)
                
            else:
                print("❌ SimulEval执行失败")
                print("错误输出:")
                print(result.stderr)
                
        except subprocess.TimeoutExpired:
            print("⏰ 执行超时")
        except Exception as e:
            print(f"💥 执行异常: {e}")

def parse_simuleval_output(output):
    """解析SimulEval输出"""
    lines = output.strip().split('\n')
    
    bleu_score = None
    latency = None
    
    for line in lines:
        if 'BLEU' in line:
            try:
                # 提取BLEU分数
                parts = line.split()
                for i, part in enumerate(parts):
                    if 'BLEU' in part and i + 1 < len(parts):
                        bleu_score = float(parts[i + 1])
                        break
            except:
                pass
        
        if 'AL' in line or 'latency' in line.lower():
            try:
                # 提取延迟
                parts = line.split()
                for part in parts:
                    try:
                        if '.' in part:
                            latency = float(part)
                            break
                    except:
                        continue
            except:
                pass
    
    print("\n📊 性能指标:")
    if bleu_score is not None:
        print(f"   BLEU分数: {bleu_score:.2f}")
        if bleu_score >= 35:
            print("   ✅ BLEU分数达标 (≥35)")
        else:
            print(f"   ⚠️ BLEU分数未达标 (目标≥35, 当前{bleu_score:.2f})")
    else:
        print("   ❓ 未找到BLEU分数")
    
    if latency is not None:
        print(f"   平均延迟: {latency:.2f}ms")
        if latency <= 300:
            print("   ✅ 延迟达标 (≤300ms)")
        else:
            print(f"   ⚠️ 延迟超标 (目标≤300ms, 当前{latency:.2f}ms)")
    else:
        print("   ❓ 未找到延迟信息")
    
    # 计算综合得分
    if bleu_score is not None and latency is not None:
        # 使用简化的评分公式
        score = bleu_score * 0.7 + max(0, (300 - latency) / 300 * 30) * 0.3
        print(f"   综合得分: {score:.2f}")
        if score >= 30:
            print("   🎉 综合得分达标 (≥30)")
        else:
            print(f"   📈 需要优化 (目标≥30, 当前{score:.2f})")

def main():
    """主函数"""
    print("🔍 流式中英机器翻译系统 - 简化测试")
    print("=" * 50)
    
    # 检查文件
    required_files = [
        "submit/my_agent.py",
        "../dataset/dataset/train.zh",
        "../dataset/dataset/train.en"
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ 缺少必要文件:")
        for file in missing_files:
            print(f"   - {file}")
        return
    
    print("✅ 所有必要文件存在")
    
    # 运行测试
    run_original_agent_test()
    
    print("\n🏁 测试完成!")

if __name__ == "__main__":
    main()