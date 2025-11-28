from common.utilities.util_menu_access import MenuAccess
import feffery_antd_components as fac
import feffery_utils_components as fuc
from typing import List
from dash import html
from dash_components import Card, Table
from database.sql_db.dao import dao_sys
from common.utilities.util_logger import Log
import dash_callback.application.dashboard_.system_monitor_c  # noqa
import re

# 二级菜单的标题、图标和显示顺序
title = '系统监控'
icon = None
order = 4

access_metas = ('系统监控-页面',)
logger = Log.get_logger(__name__)


def host_ip_to_id(host_ip: str) -> str:
    """将主机IP地址转换为安全的组件ID"""
    # 将IP地址中的点号和其他特殊字符替换为下划线
    return re.sub(r'[^a-zA-Z0-9_]', '_', host_ip)


def get_host_ips() -> List[str]:
    """优先调用 DAO 的唯一主机接口，缺失时回退到现有数据"""
    if hasattr(dao_sys, 'get_unique_host_ips'):
        try:
            host_ips = dao_sys.get_unique_host_ips()
            if host_ips:
                return host_ips
        except Exception as exc:
            logger.warning(f'调用 get_unique_host_ips 失败: {exc}')

    # 回退：从系统监控数据里提取 host 字段
    try:
        data = dao_sys.get_system_monitor_data()
        fallback_hosts = sorted(
            {item.get('host') for item in data if item.get('host') and item.get('host') != '未设置'}
        )
        return fallback_hosts
    except Exception as exc:
        logger.error(f'回退获取主机列表失败: {exc}')
        return []


def render_content(menu_access: MenuAccess, **kwargs):
    # 获取所有主机IP列表
    host_ips = get_host_ips()
    monitor_data = dao_sys.get_system_monitor_data()
    
    # 为每个主机IP创建可折叠面板
    collapse_panels = []
    for idx, host_ip in enumerate(host_ips):
        host_id = host_ip_to_id(host_ip)
        host_rows = [
            {
                'syscode': item.get('syscode'),
                'sysname': item.get('sysname'),
                'launch': item.get('launch'),
                'status': item.get('status'),
                'infotype': item.get('infotype'),
                'lastdatetime': item.get('lastdatetime'),
            }
            for item in monitor_data
            if item.get('host') == host_ip
        ]
        # 使用字典ID支持模式匹配回调
        collapse_id = {'type': 'system-monitor-collapse', 'index': host_id}
        table_id = {'type': 'system-monitor-host-table', 'index': host_id}
        
        collapse_panels.append(
            fac.AntdCollapse(
                id=collapse_id,
                title=f'主机IP: {host_ip}',
                children=html.Div(
                    Table(
                        id=table_id,
                        columns=[
                            {'title': '系统编码', 'dataIndex': 'syscode', 'width': '12%'},
                            {'title': '模块名称', 'dataIndex': 'sysname', 'width': '15%'},
                            {'title': '运行程序', 'dataIndex': 'launch', 'width': '20%'},
                            {'title': '运行状态', 'dataIndex': 'status', 'width': '10%'},
                            {'title': '信息类型', 'dataIndex': 'infotype', 'width': '10%'},
                            {'title': '最后响应时间', 'dataIndex': 'lastdatetime', 'width': '18%'},
                        ],
                        data=host_rows,
                        pageSize=30,
                    ),
                    style={'padding': '16px 0'},
                ),
                isOpen=False,
                bordered=True,
                style={'marginBottom': '16px'},
            )
        )
    
    return [
        # 初始化触发器
        fuc.FefferyTimeout(id='system-monitor-init-timeout', delay=0),
        Card(
            html.Div(
                collapse_panels if collapse_panels else [
                    html.Div('暂无主机IP数据', style={'textAlign': 'center', 'padding': '20px'})
                ],
                style={'width': '100%'},
            ),
            style={'width': '100%'},
        ),
    ]

