#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试AntdTable修复
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

def test_antd_table_import():
    """测试AntdTable导入和基本功能"""
    print("=== 测试AntdTable组件 ===")
    
    try:
        import feffery_antd_components as fac
        print("✅ 成功导入 feffery_antd_components")
        
        # 测试创建简单的表格
        test_table = fac.AntdTable(
            id='test-table',
            columns=[
                {'title': '名称', 'dataIndex': 'name'},
                {'title': '值', 'dataIndex': 'value'}
            ],
            data=[
                {'name': '测试1', 'value': '值1'},
                {'name': '测试2', 'value': '值2'}
            ],
            bordered=True
        )
        print("✅ 成功创建AntdTable组件")
        
        return True
        
    except Exception as e:
        print(f"❌ AntdTable测试失败: {e}")
        return False

def test_database_connection():
    """测试数据库连接"""
    print("\n=== 测试数据库连接 ===")
    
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
        print(f"❌ 数据库连接测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("开始测试AntdTable修复...")
    
    # 测试AntdTable组件
    if not test_antd_table_import():
        print("❌ AntdTable组件测试失败")
        return
    
    # 测试数据库连接
    if not test_database_connection():
        print("❌ 数据库连接测试失败")
        return
    
    print("\n🎉 所有测试通过！AntdTable修复成功！")
    print("现在可以启动应用程序了。")

if __name__ == "__main__":
    main()
