#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统管理功能测试脚本
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.database.sql_db.dao import dao_sys

def test_system_management_functions():
    """测试系统管理相关功能"""
    print("=== 系统管理功能测试 ===")
    
    # 测试获取系统状态数据
    print("\n1. 测试获取系统状态数据:")
    try:
        state_data = dao_sys.get_sys_state_data()
        print(f"   获取到 {len(state_data)} 条系统状态数据")
        if state_data:
            print(f"   示例数据: {state_data[0]}")
    except Exception as e:
        print(f"   错误: {e}")
    
    # 测试获取功能列表
    print("\n2. 测试获取功能列表:")
    try:
        function_list = dao_sys.get_function_list()
        print(f"   获取到 {len(function_list)} 个功能模块")
        if function_list:
            print(f"   示例模块: {function_list[0]}")
    except Exception as e:
        print(f"   错误: {e}")
    
    # 测试搜索功能
    print("\n3. 测试搜索功能:")
    try:
        search_results = dao_sys.get_function_list(syscode="", sysname="")
        print(f"   搜索到 {len(search_results)} 个结果")
    except Exception as e:
        print(f"   错误: {e}")
    
    # 测试获取单个模块信息
    print("\n4. 测试获取单个模块信息:")
    try:
        if function_list:
            test_syscode = function_list[0]['syscode']
            module_info = dao_sys.get_syscode_by_code(test_syscode)
            if module_info:
                print(f"   成功获取模块 {test_syscode} 的信息")
                print(f"   模块信息: {module_info}")
            else:
                print(f"   未找到模块 {test_syscode}")
    except Exception as e:
        print(f"   错误: {e}")
    
    # 测试获取任务信息
    print("\n5. 测试获取任务信息:")
    try:
        if function_list:
            test_syscode = function_list[0]['syscode']
            task_info = dao_sys.get_task_info_by_syscode(test_syscode)
            if task_info:
                print(f"   成功获取任务 {test_syscode} 的信息")
                print(f"   任务信息: {task_info}")
            else:
                print(f"   未找到任务 {test_syscode}")
    except Exception as e:
        print(f"   错误: {e}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_system_management_functions()
