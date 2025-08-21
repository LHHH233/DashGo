from common.utilities.util_menu_access import MenuAccess
import feffery_utils_components as fuc
import feffery_antd_components as fac
from common.utilities.util_logger import Log
from dash import html, dcc
from dash_components import Card, Table
from i18n import t__default
from database.sql_db.dao import dao_sys

# 二级菜单的标题、图标和显示顺序
title = '任务监控'
icon = None
order = 3
logger = Log.get_logger(__name__)

access_metas = ('任务监控-页面',)


def render_content(menu_access: MenuAccess, **kwargs):
    # 使用新的数据获取函数：从SysState表获取任务信息，从Syscode表获取系统基本信息
    initial_data = dao_sys.get_system_monitor_data()
    
    return [
        # 任务监控表格
        Card(
            Table(
                id='table-click-event-demo',
                columns=[
                    {'title': '系统编码', 'dataIndex': 'syscode', 'width': '10%'},
                    {'title': '系统名称', 'dataIndex': 'sysname', 'width': '12%'},
                    {'title': '主机', 'dataIndex': 'host', 'width': '10%'},
                    {'title': '信息类型', 'dataIndex': 'infotype', 'width': '10%'},
                    {'title': '任务日期', 'dataIndex': 'taskdate', 'width': '12%'},
                    {'title': '最后响应时间', 'dataIndex': 'lastdatetime', 'width': '12%'},
                    {'title': '信息内容', 'dataIndex': 'infotext', 'width': '20%'},
                    {'title': '操作', 'dataIndex': 'operation', 'renderOptions': {'renderType': 'button'}},
                ],
                data=[
                    {
                        'key': i['syscode'],
                        **i,
                        'operation': [
                            {
                                'content': '详情',
                                'type': 'primary',
                                'custom': f"detail:{i['syscode']}:{i['sysname']}",
                                'danger': False,
                            },
                        ],
                    }
                    for i in initial_data
                ],
                pageSize=20,
            ),
            style={'width': '100%'},
        ),
        
        # 隐藏的详情页面跳转组件容器
        html.Div(id='detail-redirect-container', style={'display': 'none'}),
    ]
