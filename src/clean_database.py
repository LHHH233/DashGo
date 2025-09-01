# -*- coding: utf-8 -*-
"""
清理数据库中的不匹配表
"""
from database.sql_db.conn import db

def clean_database():
    """清理数据库中的不匹配表"""
    try:
        db_instance = db()
        print("正在清理数据库...")
        
        # 删除现有的表（按照依赖关系的反序）
        tables_to_drop = [
            'sys_role_access_meta',
            'sys_group_user', 
            'sys_group_role',
            'sys_group',
            'sys_role',
            'sys_user',
            'sys_announcement',
            'oauth2_token',
            'oauth2_authorization_code', 
            'oauth2_client',
            'sys_apscheduler_running',
            'sys_apscheduler_extract_value',
            'sys_apscheduler_results',
            'sys_listen_api',
            'sys_notify_api',
            'apscheduler_jobs_active_listen'
        ]
        
        for table in tables_to_drop:
            try:
                db_instance.execute_sql(f"DROP TABLE IF EXISTS {table} CASCADE")
                print(f"已删除表: {table}")
            except Exception as e:
                print(f"删除表 {table} 时出错: {e}")
                
        print("数据库清理完成！")
        
    except Exception as e:
        print(f"清理数据库失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    response = input("这将删除所有现有的表，确定要继续吗？(y/N): ")
    if response.lower() == 'y':
        clean_database()
    else:
        print("操作已取消")
