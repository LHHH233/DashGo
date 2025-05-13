from common.utilities.util_menu_access import MenuAccess
import feffery_antd_components as fac
import feffery_utils_components as fuc
from common.utilities.util_logger import Log
from dash_components import Card
from database.sql_db.dao import dao_sys_state
from dash.dependencies import Input, Output, State
from server import app
from dash import dcc

# 二级菜单标题、图标、排序
title = '任务监控页面'
icon = 'icon-appstore'  # 有些版本可以用antd图标
order = 2
logger = Log.get_logger(__name__)

# 权限注册，固定写 access_metas
access_metas = (
    '测试应用-基础权限',
    '测试应用-功能1',
    '测试应用-功能2',
)

# 页面渲染，固定写 render_content
def render_content(menu_access: MenuAccess, **kwargs):
    data = dao_sys_state.get_sys_state_data()

    return [
        fac.AntdTable(
            id='table-click-event-demo',
            columns=[
                {'title': '系统编码', 'dataIndex': 'syscode', 'width': '10%'},
                {'title': '系统名称', 'dataIndex': 'sysname', 'width': '20%'},
                {'title': '信息类型', 'dataIndex': 'infotype', 'width': '10%'},
                {'title': '任务日期', 'dataIndex': 'taskdate', 'width': '20%'},
                {'title': '最后响应时间', 'dataIndex': 'lastdatetime', 'width': '20%'},
                {'title': '信息内容', 'dataIndex': 'infotext', 'width': '20%'},
            ],
            data=data,
            pagination={
                        'total': len(data),
                        'current': 1,
                        'pageSize': 45,
                        'showSizeChanger': True,
                        'pageSizeOptions': [45, 90, 180],
                        'position': 'bottomCenter',
                        'showQuickJumper': True,
                    },
            bordered=True,
            rowHoverable=True,  # 鼠标悬停高亮
           
            enableCellClickListenColumns=['syscode', 'sysname', 'infotype', 'taskdate', 'lastdatetime', 'infotext']
        ),
        fac.AntdDrawer(
            [
                fac.AntdTable(
                    id='res-table',
                    columns=[
                        {'title': '信息分类', 'dataIndex': 'infotype', "width": "10%"},
                        {'title': "时间", 'dataIndex': "infotime", "width": "15%"},
                        {'title': '消息内容', 'dataIndex': 'infotext', "width": "20%"},
                    ],
                    data=[],  # 初始化空数据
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
            ],
            id='drawer_basic_demo',
            title='消息日志',
            width="60vw",
        ),
        dcc.Store(id="syscode-store", data="") # 用于存储当前 syscode（状态保存）
    ]

from dash import ctx

@app.callback(
    Output('drawer_basic_demo', 'visible'),
    Output('syscode-store', 'data'),  # 保存当前 syscode
    [
        Input('table-click-event-demo', 'nClicksCell'),
        Input('table-click-event-demo', 'nDoubleClicksCell'),
    ],
    [
        State('table-click-event-demo', 'recentlyCellClickRecord'),
        State('table-click-event-demo', 'recentlyCellDoubleClickRecord'),

    ],
    prevent_initial_call=True,
)
def show_drawer(nc, ndc, click_record, double_click_record):
    triggered = ctx.triggered_id
    record = double_click_record if triggered == 'table-click-event-demo' and ndc else click_record

    if record:
        syscode = record.get("syscode")
        return True, syscode
    return False, ""


@app.callback(
    Output('res-table', 'data'),
    Output('res-table', 'pagination'),
    [
        Input('res-table', 'pagination'),
        Input('syscode-store', 'data')  # 当前系统编码
    ],
    prevent_initial_call=True,
)
def update_table_data(pagination, syscode):
    if not syscode:
        return [], {'total': 0, 'current': 1, 'pageSize': 45}

    current = pagination.get("current", 1)
    page_size = pagination.get("pageSize", 45)
    pageno = current - 1

    total, info_list = dao_sys_state.get_sys_info_data(syscode, pageno=pageno, rows=page_size)
    print(f"当前页码: {current}, 每页大小: {page_size}, 总记录数: {total}")

    return info_list, {
        'total': total,
        'current': current,
        'pageSize': page_size,
        'showSizeChanger': True,
        'pageSizeOptions': [10, 20, 30],
        'position': 'bottomCenter',
        'showQuickJumper': True,
    }