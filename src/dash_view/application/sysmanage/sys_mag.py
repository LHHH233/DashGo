
from common.utilities.util_logger import Log
from dash import html, Input, Output, State
import feffery_antd_components as fac
from database.sql_db.dao import dao_sys
from server import app
title='系统管理'
icon= None
order=2
logger= Log.get_logger(__name__)

# 权限注册
access_metas = (
    '系统管理-页面',
)


def render_content(menu_access, **kwargs):
    # 初始数据加载
    initial_data = dao_sys.get_function_list()

    return html.Div(
        [
            # 搜索栏
           fac.AntdRow(
              [
                fac.AntdCol(
                    fac.AntdSpace(
                        [
                            fac.AntdInput(id='syscode-input', placeholder='系统编码', allowClear=True, style={'width': 200}),
                            fac.AntdInput(id='sysname-input', placeholder='模块名称', allowClear=True, style={'width': 200}),
                            fac.AntdButton('搜索', id='search-button', type='primary')
                        ]
                    ),
                    span=18
                ),
                fac.AntdCol(
                    fac.AntdButton('新增模块', id='add-module-button', type='dashed',variant='solid',color='primary'),
                    span=6,
                    style={'textAlign': 'right'}
                )
            ],
            style={'marginBottom': '16px'}
            ),
            # 表格
            fac.AntdTable(
                id='syscode-table',
                columns=[
                    {'title': '系统编码', 'dataIndex': 'syscode'},
                    {'title': '模块名称', 'dataIndex': 'sysname'},
                    {'title': '运行程序', 'dataIndex': 'launch'},
                    {'title': '主机ip地址', 'dataIndex': 'host'},
                    {'title': '模块状态', 'dataIndex': 'flag'},
                    {'title': '备注', 'dataIndex': 'remark'}
                ],
                data=initial_data,  # 初始化加载
                pagination={
                    'total': 0,
                    'current': 1,
                    'pageSize': 45,
                    'showSizeChanger': True,
                    'pageSizeOptions': [45, 90, 180],
                    'position': 'bottomCenter',
                    'showQuickJumper': True,
                },
                bordered=True,
            )
        ]
    )


@app.callback(
    Output('syscode-table', 'data'),
    Input('search-button', 'nClicks'),
    State('syscode-input', 'value'),
    State('sysname-input', 'value'),
    prevent_initial_call=True
)
def update_table(n, syscode, sysname):
    data = dao_sys.get_function_list(
        syscode=syscode or '',
        sysname=sysname or ''
    )
    return data
