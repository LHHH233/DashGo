# -*- coding: utf-8 -*-
"""
数据库备份脚本
"""
import os
import datetime
from config.dashgo_conf import SqlDbConf

def backup_database():
    """备份数据库"""
    try:
        # 创建备份目录
        backup_dir = "database_backup"
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
            print(f"创建备份目录: {backup_dir}")
        
        # 生成备份文件名（包含时间戳）
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"{backup_dir}/dashgo_backup_{timestamp}.sql"
        
        # 构建pg_dump命令
        if SqlDbConf.RDB_TYPE == 'postgres':
            # PostgreSQL备份命令
            dump_cmd = f'pg_dump -h {SqlDbConf.HOST} -p {SqlDbConf.PORT} -U {SqlDbConf.USER} -d {SqlDbConf.DATABASE} -f "{backup_file}"'
            
            print("正在备份PostgreSQL数据库...")
            print(f"备份命令: {dump_cmd}")
            print(f"备份文件: {backup_file}")
            
            # 设置环境变量（避免密码提示）
            env = os.environ.copy()
            env['PGPASSWORD'] = SqlDbConf.PASSWORD
            
            # 执行备份命令
            import subprocess
            result = subprocess.run(dump_cmd, shell=True, env=env, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"数据库备份成功！备份文件: {backup_file}")
                
                # 显示备份文件大小
                if os.path.exists(backup_file):
                    file_size = os.path.getsize(backup_file)
                    print(f"备份文件大小: {file_size / 1024:.2f} KB")
            else:
                print(f"数据库备份失败！错误信息:")
                print(f"STDOUT: {result.stdout}")
                print(f"STDERR: {result.stderr}")
                
        elif SqlDbConf.RDB_TYPE == 'mysql':
            # MySQL备份命令
            dump_cmd = f'mysqldump -h {SqlDbConf.HOST} -P {SqlDbConf.PORT} -u {SqlDbConf.USER} -p{SqlDbConf.PASSWORD} {SqlDbConf.DATABASE} > "{backup_file}"'
            
            print("正在备份MySQL数据库...")
            print(f"备份命令: {dump_cmd}")
            print(f"备份文件: {backup_file}")
            
            # 执行备份命令
            import subprocess
            result = subprocess.run(dump_cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"数据库备份成功！备份文件: {backup_file}")
                
                # 显示备份文件大小
                if os.path.exists(backup_file):
                    file_size = os.path.getsize(backup_file)
                    print(f"备份文件大小: {file_size / 1024:.2f} KB")
            else:
                print(f"数据库备份失败！错误信息:")
                print(f"STDOUT: {result.stdout}")
                print(f"STDERR: {result.stderr}")
                
        else:
            print(f"不支持的数据库类型: {SqlDbConf.RDB_TYPE}")
            return False
            
        return True
        
    except Exception as e:
        print(f"备份数据库时出错: {e}")
        import traceback
        traceback.print_exc()
        return False

def list_backup_files():
    """列出所有备份文件"""
    backup_dir = "database_backup"
    if not os.path.exists(backup_dir):
        print("备份目录不存在")
        return
    
    backup_files = [f for f in os.listdir(backup_dir) if f.endswith('.sql')]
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
    print("=== 数据库备份工具 ===")
    print("1. 备份数据库")
    print("2. 查看现有备份")
    
    choice = input("请选择操作 (1/2): ").strip()
    
    if choice == "1":
        print("\n开始备份数据库...")
        if backup_database():
            print("\n备份完成！")
        else:
            print("\n备份失败！")
    elif choice == "2":
        print("\n查看现有备份...")
        list_backup_files()
    else:
        print("无效选择")
