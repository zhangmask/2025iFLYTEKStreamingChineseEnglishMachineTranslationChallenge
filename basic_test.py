#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基本测试脚本 - 测试代理类的基本功能
"""

import sys
import os

# 添加submit目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'submit'))

def test_agent_import():
    """测试代理类导入"""
    try:
        from my_agent import OpusMTZhEnAgent
        print("✅ 代理类导入成功")
        return True
    except Exception as e:
        print(f"❌ 代理类导入失败: {e}")
        return False

def test_agent_creation():
    """测试代理类创建"""
    try:
        from my_agent import OpusMTZhEnAgent
        
        # 创建简单的参数对象
        class SimpleArgs:
            def __init__(self):
                self.waitk = 3
                self.device = "cpu"
        
        args = SimpleArgs()
        agent = OpusMTZhEnAgent(args)
        print("✅ 代理类创建成功")
        return True
    except Exception as e:
        print(f"❌ 代理类创建失败: {e}")
        return False

def main():
    print("🚀 开始基本测试...")
    
    tests = [
        ("代理类导入", test_agent_import),
        ("代理类创建", test_agent_creation),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 测试: {test_name}")
        if test_func():
            passed += 1
    
    print(f"\n🏁 测试完成! 通过: {passed}/{total}")
    
    if passed == total:
        print("✅ 所有测试通过!")
        return 0
    else:
        print("❌ 部分测试失败!")
        return 1

if __name__ == "__main__":
    sys.exit(main())