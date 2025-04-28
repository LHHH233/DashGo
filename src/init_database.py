# -*- coding: utf-8 -*-

# @File    : init_database.py.py
# @Date    : 2025-04-16
# @Author  : Dovelet


"""
用于初始化数据库的脚本
"""
from database.sql_db.conn import create_rds_table, init_rds_data

if __name__ == "__main__":
    create_rds_table()
    init_rds_data()
    print("初始化完成！")

