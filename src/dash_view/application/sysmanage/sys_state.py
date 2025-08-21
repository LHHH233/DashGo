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
                                'custom': 'detail:' + i['syscode'],
                            },
                        ],
                    }
                    for i in initial_data
                ],
                pageSize=20,
            ),
            style={'width': '100%'},
        ),
        
        # 详情弹窗
        fac.AntdModal(
            id='task-detail-modal',
            title='任务详情',
            width="80vw",
            visible=False,
            children=[
                fac.AntdSpin(
                    id='detail-table-loading',
                    children=fac.AntdTable(
                        id='detail-table',
                        columns=[
                            {'title': '系统编码', 'dataIndex': 'syscode', 'width': '10%'},
                            {'title': '信息类型', 'dataIndex': 'infotype', 'width': '12%'},
                            {'title': '信息时间', 'dataIndex': 'infotime', 'width': '15%'},
                            {'title': '任务日期', 'dataIndex': 'taskdate', 'width': '12%'},
                            {'title': '任务标志', 'dataIndex': 'flag', 'width': '10%'},
                            {'title': '信息内容', 'dataIndex': 'infotext', 'width': '33%'},
                        ],
                        data=[],
                        pagination={
                            'total': 0,
                            'current': 1,
                            'pageSize': 20,
                            'showSizeChanger': True,
                            'pageSizeOptions': [20, 50, 100],
                            'position': 'bottomCenter',
                            'showQuickJumper': True,
                        }
                    )
                )
            ]
        ),
        
        fac.AntdDrawer(
            id='drawer_basic_demo',
            title='消息日志',
            width="60vw",
            children=[
                fac.AntdSpin(
                    id='res-table-loading',
                    children=fac.AntdTable(
                        id='res-table',
                        columns=[
                            {'title': '信息分类', 'dataIndex': 'infotype', "width": "10%"},
                            {'title': "时间", 'dataIndex': "infotime", "width": "15%"},
                            {'title': '消息内容', 'dataIndex': 'infotext', "width": "20%"},
                        ],
                        data=[],
                        pagination={
                            'total': 0,
                            'current': 1,
                            'pageSize': 45,
                            'showSizeChanger': True,
                            'pageSizeOptions': [45, 90, 180],
                            'position': 'bottomCenter',
                            'showQuickJumper': True,
                        }
                    )
                )
            ]
        ),
        
        dcc.Store(id="syscode-store", data=""),
        dcc.Store(id="loading-text-store", data=""),
        html.Div(id='current-edit-task-syscode', style={'display': 'none'}),
        html.Div(id='task-message', style={'marginTop': '16px'})
    ]
