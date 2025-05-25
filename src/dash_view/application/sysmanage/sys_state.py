from common.utilities.util_menu_access import MenuAccess
import feffery_antd_components as fac
from common.utilities.util_logger import Log
from database.sql_db.dao import dao_sys_state
from server import app
from dash import dcc
import dash_callback.application.sysmanage.sys_state_c  

# 二级菜单标题、图标、排序
title = '任务监控'
icon = 'icon-appstore'  # 有些版本可以用antd图标
order = 2
logger = Log.get_logger(__name__)

# 权限注册，固定写 access_metas
access_metas = (
    '任务监控-页面',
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
                {'title': '主机', 'dataIndex': 'host', 'width': '10%'},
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
            rowHoverable=True,
            enableCellClickListenColumns=['syscode', 'sysname', 'infotype', 'taskdate', 'lastdatetime', 'infotext']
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
        dcc.Store(id="loading-text-store", data="")  # 新增：存储加载提示文本
    ]

# from dash import ctx

# @app.callback(
#     Output('drawer_basic_demo', 'visible'),
#     Output('syscode-store', 'data'),  # 保存当前 syscode
#     [
#         Input('table-click-event-demo', 'nClicksCell'),
#         Input('table-click-event-demo', 'nDoubleClicksCell'),
#     ],
#     [
#         State('table-click-event-demo', 'recentlyCellClickRecord'),
#         State('table-click-event-demo', 'recentlyCellDoubleClickRecord'),

#     ],
#     prevent_initial_call=True,
# )
# def show_drawer(nc, ndc, click_record, double_click_record):
#     triggered = ctx.triggered_id
#     record = double_click_record if triggered == 'table-click-event-demo' and ndc else click_record

#     if record:
#         syscode = record.get("syscode")
#         return True, syscode
#     return False, ""


# @app.callback(
#     Output('res-table', 'data'),
#     Output('res-table', 'pagination'),
#     [
#         Input('res-table', 'pagination'),
#         Input('syscode-store', 'data')  # 当前系统编码
#     ],
#     prevent_initial_call=True,
# )
# def update_table_data(pagination, syscode):
#     if not syscode:
#         return [], {'total': 0, 'current': 1, 'pageSize': 45}

#     current = pagination.get("current", 1)
#     page_size = pagination.get("pageSize", 45)
#     pageno = current - 1

#     total, info_list = dao_sys_state.get_sys_info_data(syscode, pageno=pageno, rows=page_size)
#     print(f"当前页码: {current}, 每页大小: {page_size}, 总记录数: {total}")

#     return info_list, {
#         'total': total,
#         'current': current,
#         'pageSize': page_size,
#         'showSizeChanger': True,
#         'pageSizeOptions': [10, 20, 30],
#         'position': 'bottomCenter',
#         'showQuickJumper': True,
#     }

# # 加载状态控制回调
# @app.callback(
#     Output('res-table-loading', 'spinning'),
#     Output('res-table-loading', 'tip'),
#     Input('res-table', 'data'),
#     State('loading-text-store', 'data'),
#     prevent_initial_call=True
# )
# def update_loading_status(table_data, loading_text):
#     if table_data is None or len(table_data) == 0:
#         return True, loading_text or "正在加载数据..."
#     return False, None
