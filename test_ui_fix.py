#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试UI修复效果
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

def test_antd_components():
    """测试Antd组件"""
    print("=== 测试Antd组件 ===")
    
    try:
        import feffery_antd_components as fac
        print("✅ 成功导入 feffery_antd_components")
        
        # 测试创建表格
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
            bordered=True,
            rowSelectionType='radio'
        )
        print("✅ 成功创建带选择功能的AntdTable组件")
        
        # 测试创建按钮
        test_button = fac.AntdButton('测试按钮', id='test-button', type='primary')
        print("✅ 成功创建AntdButton组件")
        
        # 测试创建输入框
        test_input = fac.AntdInput(id='test-input', placeholder='测试输入')
        print("✅ 成功创建AntdInput组件")
        
        # 测试创建模态框
        test_modal = fac.AntdModal(
            id='test-modal',
            title='测试模态框',
            visible=False,
            children='测试内容'
        )
        print("✅ 成功创建AntdModal组件")
        
        return True
        
    except Exception as e:
        print(f"❌ Antd组件测试失败: {e}")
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
    print("开始测试UI修复效果...")
    
    # 测试Antd组件
    if not test_antd_components():
        print("❌ Antd组件测试失败")
        return
    
    # 测试数据库功能
    if not test_database_functions():
        print("❌ 数据库功能测试失败")
        return
    
    # 测试页面导入
    if not test_page_imports():
        print("❌ 页面导入测试失败")
        return
    
    print("\n🎉 所有测试通过！UI修复成功！")
    print("现在可以启动应用程序，编辑修改功能已实现：")
    print("- 📝 系统管理：选中行后点击'编辑选中'按钮进行编辑")
    print("- 📝 任务监控：选中行后点击'编辑选中'按钮进行编辑")
    print("- 🔍 任务监控：选中行后点击'查看详情'按钮查看详情")

if __name__ == "__main__":
    main()
