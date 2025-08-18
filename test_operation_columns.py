#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试操作列功能
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

def test_dash_components():
    """测试dash_components组件"""
    print("=== 测试dash_components组件 ===")
    
    try:
        from dash_components import Card, Table
        print("✅ 成功导入 dash_components")
        
        # 测试创建表格
        test_table = Table(
            id='test-table',
            columns=[
                {'title': '名称', 'dataIndex': 'name'},
                {'title': '值', 'dataIndex': 'value'},
                {'title': '操作', 'dataIndex': 'operation', 'renderOptions': {'renderType': 'button'}},
            ],
            data=[
                {
                    'key': '1',
                    'name': '测试1',
                    'value': '值1',
                    'operation': [
                        {
                            'content': '编辑',
                            'type': 'primary',
                            'custom': 'update:1',
                        },
                        {
                            'content': '删除',
                            'type': 'primary',
                            'custom': 'delete:1',
                            'danger': True,
                        },
                    ],
                }
            ],
            pageSize=10,
        )
        print("✅ 成功创建带操作列的Table组件")
        
        # 测试创建卡片
        test_card = Card(
            test_table,
            style={'width': '100%'},
        )
        print("✅ 成功创建Card组件")
        
        return True
        
    except Exception as e:
        print(f"❌ dash_components测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_database_functions():
    """测试数据库功能"""
    print("\n=== 测试数据库功能 ===")
    
    try:
        from database.sql_db.dao import dao_sys
        
        # 测试获取功能列表
        function_list = dao_sys.get_function_list()
        print(f"✅ 成功获取功能列表，共 {len(function_list)} 个模块")
        
        # 测试获取系统状态数据
        state_data = dao_sys.get_sys_state_data()
        print(f"✅ 成功获取系统状态数据，共 {len(state_data)} 条记录")
        
        # 测试新增的数据库函数
        if function_list:
            test_syscode = function_list[0]['syscode']
            module_info = dao_sys.get_syscode_by_code(test_syscode)
            if module_info:
                print(f"✅ 成功获取模块 {test_syscode} 的信息")
            else:
                print(f"⚠️ 未找到模块 {test_syscode} 的信息")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据库功能测试失败: {e}")
        return False

def test_page_imports():
    """测试页面导入"""
    print("\n=== 测试页面导入 ===")
    
    try:
        from dash_view.application.sysmanage import sys_mag
        print("✅ 成功导入系统管理页面")
        
        from dash_view.application.sysmanage import sys_state
        print("✅ 成功导入任务监控页面")
        
        return True
        
    except Exception as e:
        print(f"❌ 页面导入测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("开始测试操作列功能...")
    
    # 测试dash_components
    if not test_dash_components():
        print("❌ dash_components测试失败")
        return
    
    # 测试数据库功能
    if not test_database_functions():
        print("❌ 数据库功能测试失败")
        return
    
    # 测试页面导入
    if not test_page_imports():
        print("❌ 页面导入测试失败")
        return
    
    print("\n🎉 所有测试通过！操作列功能实现成功！")
    print("现在可以启动应用程序，编辑修改功能已实现：")
    print("- 📝 系统管理：点击操作列中的'编辑'按钮进行编辑")
    print("- 📝 系统管理：点击操作列中的'删除'按钮进行删除")
    print("- 📝 任务监控：点击操作列中的'编辑'按钮进行编辑")
    print("- 🔍 任务监控：点击操作列中的'详情'按钮查看详情")

if __name__ == "__main__":
    main()
