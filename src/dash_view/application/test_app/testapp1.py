from common.utilities.util_menu_access import MenuAccess
import feffery_antd_components as fac
import feffery_utils_components as fuc
from common.utilities.util_logger import Log
from dash_components import Card
from database.sql_db.dao import dao_sys_state
from dash.dependencies import Input, Output, State
from server import app

# 二级菜单标题、图标、排序
title = '测试应用'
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
    # datainfo = dao_sys_state.get_sys_info_data()
    # print('[DEBUG] 数据示例:', datainfo[:1]),  # 打印第一条数据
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
            bordered=True,
            enableCellClickListenColumns=['syscode', 'sysname', 'infotype', 'taskdate', 'lastdatetime', 'infotext']
        ),
        fac.AntdDrawer(
            [
                fac.AntdTable(
                    id='res-table',
                    columns=[
                        {'title': '信息分类', 'dataIndex': 'infotype', "width": "10%"},
                        {'title': "时间", 'dataIndex': "result_type", "width": "15%",'renderOptions': {'renderType': 'status-badge'}},
                        {'title': '消息内容', 'dataIndex': 'infotext', "width": "20%"},
                    ],
                    data=[],
                    # data = drawer_info(recentlyCellClickRecord),
                    pagination={
                        'total': 0,
                        'current': 1,
                        'pageSize': 10,
                        'showSizeChanger': True,
                        'pageSizeOptions': [10, 20, 30],
                        'position': 'bottomCenter',
                        'showQuickJumper': True,
                    }
                )
            ],
            id='drawer_basic_demo',
            title='消息日志',
            width="60vw",
        ),
    ]
    
@app.callback(
    Output('drawer_basic_demo', 'visible'),
    [
        Input('table-click-event-demo', 'nClicksCell'),     # 单击次数
        Input('table-click-event-demo', 'nDoubleClicksCell'),   # 双击次数
    ],
    [
        State('table-click-event-demo', 'enableCellClickListenColumns'),
        State('table-click-event-demo', 'recentlyCellClickColumn'),
        State('table-click-event-demo', 'recentlyCellClickRecord'),
        State('table-click-event-demo', 'recentlyCellDoubleClickColumn'),
        State('table-click-event-demo', 'recentlyCellDoubleClickRecord'),
    ],
    prevent_initial_call=True,
)

def drawer_basic_demo(
    nClicksCell,               # 点击次数
    nDoubleClicksCell,
    enableCellClickListenColumns,
    recentlyCellClickColumn,
    recentlyCellClickRecord,
    recentlyCellDoubleClickColumn,
    recentlyCellDoubleClickRecord,
):
    print('[DEBUG] 回调触发，输入参数:', nClicksCell, nDoubleClicksCell, recentlyCellClickRecord.get('infotext'))
    return True
