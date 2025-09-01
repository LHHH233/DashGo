# -*- coding: utf-8 -*-
"""
使用Python直接连接数据库进行备份
"""
import os
import datetime
import json
from database.sql_db.conn import db

def backup_database_python():
    """使用Python直接备份数据库"""
    try:
        # 创建备份目录
        backup_dir = "database_backup"
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
            print(f"创建备份目录: {backup_dir}")
        
        # 生成备份文件名（包含时间戳）
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"{backup_dir}/dashgo_backup_{timestamp}.json"
        
        print("正在备份数据库...")
        db_instance = db()
        
        # 获取所有表名
        cursor = db_instance.execute_sql("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name")
        tables = [row[0] for row in cursor.fetchall()]
        
        # 排除不需要备份的系统表
        exclude_tables = ['t_info', 't_para', 't_state', 't_syscode', 't_test']
        tables = [table for table in tables if table not in exclude_tables]
        
        print(f"找到 {len(tables)} 个表: {tables}")
        print(f"排除的表: {exclude_tables}")
        
        backup_data = {
            'backup_time': timestamp,
            'database_info': {
                'host': db_instance.connect_params.get('host', 'unknown'),
                'database': db_instance.connect_params.get('database', 'unknown'),
                'port': db_instance.connect_params.get('port', 'unknown')
            },
            'tables': {}
        }
        
        # 备份每个表的数据和结构
        for table_name in tables:
            print(f"正在备份表: {table_name}")
            
            try:
                # 获取表结构
                cursor = db_instance.execute_sql(f"""
                    SELECT column_name, data_type, is_nullable, column_default, character_maximum_length
                    FROM information_schema.columns 
                    WHERE table_name = '{table_name}' 
                    ORDER BY ordinal_position
                """)
                columns = []
                for row in cursor.fetchall():
                    columns.append({
                        'name': row[0],
                        'type': row[1],
                        'nullable': row[2],
                        'default': row[3],
                        'max_length': row[4]
                    })
                
                # 获取表数据
                cursor = db_instance.execute_sql(f"SELECT * FROM {table_name}")
                rows = []
                for row in cursor.fetchall():
                    # 转换数据为可序列化的格式
                    serializable_row = []
                    for value in row:
                        if isinstance(value, datetime.datetime):
                            serializable_row.append(value.isoformat())
                        elif isinstance(value, datetime.date):
                            serializable_row.append(value.isoformat())
                        else:
                            serializable_row.append(value)
                    rows.append(serializable_row)
                
                # 获取列名
                column_names = [desc[0] for desc in cursor.description] if cursor.description else []
                
                backup_data['tables'][table_name] = {
                    'structure': columns,
                    'column_names': column_names,
                    'data': rows,
                    'row_count': len(rows)
                }
                
                print(f"  表 {table_name}: {len(rows)} 行数据")
                
            except Exception as e:
                print(f"  备份表 {table_name} 时出错: {e}")
                backup_data['tables'][table_name] = {
                    'error': str(e)
                }
        
        # 保存备份文件
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(backup_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n数据库备份成功！")
        print(f"备份文件: {backup_file}")
        
        # 显示备份文件大小
        if os.path.exists(backup_file):
            file_size = os.path.getsize(backup_file)
            print(f"备份文件大小: {file_size / 1024:.2f} KB")
        
        return True
        
    except Exception as e:
        print(f"备份数据库时出错: {e}")
        import traceback
        traceback.print_exc()
        return False

def restore_database_python(backup_file):
    """从备份文件恢复数据库"""
    try:
        print(f"正在从备份文件恢复: {backup_file}")
        
        # 读取备份文件
        with open(backup_file, 'r', encoding='utf-8') as f:
            backup_data = json.load(f)
        
        print(f"备份时间: {backup_data['backup_time']}")
        print(f"数据库: {backup_data['database_info']['database']}")
        print(f"表数量: {len(backup_data['tables'])}")
        
        # 确认恢复
        confirm = input("确定要恢复数据库吗？这将覆盖现有数据！(y/N): ")
        if confirm.lower() != 'y':
            print("恢复操作已取消")
            return False
        
        db_instance = db()
        
        # 恢复每个表
        for table_name, table_data in backup_data['tables'].items():
            if 'error' in table_data:
                print(f"跳过表 {table_name} (备份时出错)")
                continue
                
            print(f"正在恢复表: {table_name}")
            
            try:
                # 删除现有表（如果存在）
                db_instance.execute_sql(f"DROP TABLE IF EXISTS {table_name} CASCADE")
                
                # 创建表结构
                if 'structure' in table_data and table_data['structure']:
                    columns_def = []
                    for col in table_data['structure']:
                        col_def = f"{col['name']} {col['type']}"
                        if col['max_length']:
                            col_def += f"({col['max_length']})"
                        if col['default']:
                            col_def += f" DEFAULT {col['default']}"
                        if col['nullable'] == 'NO':
                            col_def += " NOT NULL"
                        columns_def.append(col_def)
                    
                    create_sql = f"CREATE TABLE {table_name} ({', '.join(columns_def)})"
                    db_instance.execute_sql(create_sql)
                    
                    # 插入数据
                    if 'data' in table_data and table_data['data']:
                        for row in table_data['data']:
                            placeholders = ', '.join(['%s'] * len(row))
                            insert_sql = f"INSERT INTO {table_name} VALUES ({placeholders})"
                            db_instance.execute_sql(insert_sql, row)
                    
                    print(f"  表 {table_name} 恢复完成")
                
            except Exception as e:
                print(f"  恢复表 {table_name} 时出错: {e}")
        
        print("\n数据库恢复完成！")
        return True
        
    except Exception as e:
        print(f"恢复数据库时出错: {e}")
        import traceback
        traceback.print_exc()
        return False

def list_backup_files():
    """列出所有备份文件"""
    backup_dir = "database_backup"
    if not os.path.exists(backup_dir):
        print("备份目录不存在")
        return
    
    backup_files = [f for f in os.listdir(backup_dir) if f.endswith('.json')]
    if not backup_files:
        print("没有找到备份文件")
        return
    
    print("现有备份文件:")
    for i, file in enumerate(sorted(backup_files, reverse=True), 1):
        file_path = os.path.join(backup_dir, file)
        file_size = os.path.getsize(file_path)
        file_time = datetime.datetime.fromtimestamp(os.path.getmtime(file_path))
        print(f"{i}. {file} ({file_size / 1024:.2f} KB) - {file_time.strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    print("=== Python数据库备份工具 ===")
    print("1. 备份数据库")
    print("2. 查看现有备份")
    print("3. 恢复数据库")
    
    choice = input("请选择操作 (1/2/3): ").strip()
    
    if choice == "1":
        print("\n开始备份数据库...")
        if backup_database_python():
            print("\n备份完成！")
        else:
            print("\n备份失败！")
    elif choice == "2":
        print("\n查看现有备份...")
        list_backup_files()
    elif choice == "3":
        print("\n查看现有备份...")
        list_backup_files()
        backup_file = input("请输入要恢复的备份文件名: ").strip()
        if backup_file:
            restore_database_python(backup_file)
    else:
        print("无效选择")
