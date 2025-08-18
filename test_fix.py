#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修复后的系统管理功能
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

def test_imports():
    """测试导入是否正常"""
    print("=== 测试导入功能 ===")
    
    try:
        from database.sql_db.dao import dao_sys
        print("✅ 成功导入 dao_sys")
    except Exception as e:
        print(f"❌ 导入 dao_sys 失败: {e}")
        return False
    
    try:
        from dash_view.application.sysmanage import sys_mag
        print("✅ 成功导入 sys_mag")
    except Exception as e:
        print(f"❌ 导入 sys_mag 失败: {e}")
        return False
    
    try:
        from dash_view.application.sysmanage import sys_state
        print("✅ 成功导入 sys_state")
    except Exception as e:
        print(f"❌ 导入 sys_state 失败: {e}")
        return False
    
    return True

def test_database_functions():
    """测试数据库函数"""
    print("\n=== 测试数据库函数 ===")
    
    try:
        from database.sql_db.dao import dao_sys
        
        # 测试获取功能列表
        function_list = dao_sys.get_function_list()
        print(f"✅ 成功获取功能列表，共 {len(function_list)} 个模块")
        
        # 测试获取系统状态数据
        state_data = dao_sys.get_sys_state_data()
        print(f"✅ 成功获取系统状态数据，共 {len(state_data)} 条记录")
        
        return True
    except Exception as e:
        print(f"❌ 数据库函数测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("开始测试修复后的系统管理功能...")
    
    # 测试导入
    if not test_imports():
        print("❌ 导入测试失败")
        return
    
    # 测试数据库函数
    if not test_database_functions():
        print("❌ 数据库函数测试失败")
        return
    
    print("\n🎉 所有测试通过！修复成功！")
    print("\n现在可以启动应用程序了。")

if __name__ == "__main__":
    main()
