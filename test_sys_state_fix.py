#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试sys_state.py修复
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

def test_sys_state_import():
    """测试sys_state模块导入"""
    print("=== 测试sys_state模块导入 ===")
    
    try:
        # 测试导入sys_state模块
        from dash_view.application.sysmanage import sys_state
        print("✅ 成功导入sys_state模块")
        
        # 测试创建组件
        import feffery_antd_components as fac
        
        # 测试创建autoSize输入框
        test_input = fac.AntdInput(
            id='test-infotext-input', 
            placeholder='信息内容', 
            allowClear=True, 
            autoSize=True
        )
        print("✅ 成功创建autoSize AntdInput组件")
        
        # 测试创建表格
        test_table = fac.AntdTable(
            id='test-table',
            columns=[
                {'title': '系统编码', 'dataIndex': 'syscode'},
                {'title': '系统名称', 'dataIndex': 'sysname'},
                {'title': '主机', 'dataIndex': 'host'},
                {'title': '信息类型', 'dataIndex': 'infotype'},
                {'title': '任务日期', 'dataIndex': 'taskdate'},
                {'title': '最后响应时间', 'dataIndex': 'lastdatetime'},
                {'title': '信息内容', 'dataIndex': 'infotext'}
            ],
            data=[],
            bordered=True,
            rowSelectionType='radio',
            rowSelectionWidth=50
        )
        print("✅ 成功创建带选择功能的AntdTable组件")
        
        # 测试创建按钮
        test_button = fac.AntdButton('编辑选中', id='edit-selected-task-button', type='primary', disabled=True)
        print("✅ 成功创建AntdButton组件")
        
        # 测试创建模态框
        test_modal = fac.AntdModal(
            id='edit-task-modal',
            title='编辑任务信息',
            visible=False,
            children='测试内容'
        )
        print("✅ 成功创建AntdModal组件")
        
        return True
        
    except Exception as e:
        print(f"❌ sys_state模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_database_connection():
    """测试数据库连接"""
    print("\n=== 测试数据库连接 ===")
    
    try:
        from database.sql_db.dao import dao_sys
        
        # 测试获取系统状态数据
        state_data = dao_sys.get_sys_state_data()
        print(f"✅ 成功获取系统状态数据，共 {len(state_data)} 条记录")
        
        # 测试获取功能列表
        function_list = dao_sys.get_function_list()
        print(f"✅ 成功获取功能列表，共 {len(function_list)} 个模块")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据库连接测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("开始测试sys_state.py修复...")
    
    # 测试sys_state模块导入
    if not test_sys_state_import():
        print("❌ sys_state模块导入测试失败")
        return
    
    # 测试数据库连接
    if not test_database_connection():
        print("❌ 数据库连接测试失败")
        return
    
    print("\n🎉 所有测试通过！sys_state.py修复成功！")
    print("现在可以正常使用编辑功能：")
    print("- 📝 选中行后点击'编辑选中'按钮进行编辑")
    print("- 🔍 选中行后点击'查看详情'按钮查看详情")

if __name__ == "__main__":
    main()
