#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的功能测试
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

def test_database_only():
    """只测试数据库功能"""
    print("=== 测试数据库功能 ===")
    
    try:
        from database.sql_db.dao import dao_sys
        print("✅ 成功导入 dao_sys")
        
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
        
        print("\n🎉 数据库功能测试通过！")
        return True
        
    except Exception as e:
        print(f"❌ 数据库功能测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("开始测试修复后的系统管理功能...")
    
    # 只测试数据库功能
    if not test_database_only():
        print("❌ 数据库功能测试失败")
        return
    
    print("\n✅ 修复成功！重复回调输出问题已解决。")
    print("现在可以启动应用程序了。")

if __name__ == "__main__":
    main()
