from common.utilities.util_menu_access import MenuAccess
import feffery_antd_components as fac
from common.utilities.util_logger import Log
from database.sql_db.dao import dao_sys
from server import app
from dash import dcc, html, Input, Output, State
import dash_callback.application.sysmanage.sys_state_c  
import dash
from dash import ctx
from dash_components import Card, Table
from i18n import t__default

# 二级菜单标题、图标、排序
title = '任务监控'
icon = None  # 有些版本可以用antd图标
order = 1
logger = Log.get_logger(__name__)

# 权限注册，固定写 access_metas
access_metas = (
    '任务监控-页面',
)

# 页面渲染，固定写 render_content
def render_content(menu_access: MenuAccess, **kwargs):
    data = dao_sys.get_sys_state_data()

    return [
        Card(
            Table(
                id='table-click-event-demo',
                columns=[
                    {'title': '系统编码', 'dataIndex': 'syscode', 'width': '10%'},
                    {'title': '系统名称', 'dataIndex': 'sysname', 'width': '15%'},
                    {'title': '主机', 'dataIndex': 'host', 'width': '10%'},
                    {'title': '信息类型', 'dataIndex': 'infotype', 'width': '10%'},
                    {'title': '任务日期', 'dataIndex': 'taskdate', 'width': '15%'},
                    {'title': '最后响应时间', 'dataIndex': 'lastdatetime', 'width': '15%'},
                    {'title': '信息内容', 'dataIndex': 'infotext', 'width': '15%'},
                    {'title': t__default('操作'), 'dataIndex': 'operation', 'renderOptions': {'renderType': 'button'}},
                ],
                data=[
                    {
                        'key': i['syscode'],
                        **i,
                        'operation': [
                            {
                                'content': t__default('编辑'),
                                'type': 'primary',
                                'custom': 'update:' + i['syscode'],
                            },
                            {
                                'content': t__default('删除'),
                                'type': 'primary',
                                'custom': 'delete:' + i['syscode'],
                                'danger': True,
                            },
                        ],
                    }
                    for i in data
                ],
                pageSize=10,
            ),
            style={'width': '100%'},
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
        
        # 编辑任务信息模态框
        fac.AntdModal(
            id='task-mgmt-update-modal',
            title='编辑任务信息',
            visible=False,
            children=[
                fac.AntdForm(
                    [
                        fac.AntdFormItem(
                            fac.AntdText(id='task-mgmt-update-syscode'),
                            label='系统编码'
                        ),
                        fac.AntdFormItem(
                            fac.AntdInput(id='task-mgmt-update-infotype', placeholder='信息类型', allowClear=True),
                            label='信息类型',
                            required=True
                        ),
                        fac.AntdFormItem(
                            fac.AntdInput(id='task-mgmt-update-taskdate', placeholder='任务日期', allowClear=True),
                            label='任务日期',
                            required=True
                        ),
                        fac.AntdFormItem(
                            fac.AntdInput(id='task-mgmt-update-infotext', placeholder='信息内容', allowClear=True, autoSize=True),
                            label='信息内容'
                        )
                    ],
                    layout='vertical',
                    id='edit-task-form'
                )
            ],
            okText='确定',
            cancelText='取消',
            renderFooter=True
        ),

        # 删除确认对话框（任务）
        fac.AntdModal(
            id='task-mgmt-delete-affirm-modal',
            title='确认删除',
            visible=False,
            children=[
                fac.AntdText('您确定要删除任务记录 '),
                fac.AntdText(id='task-mgmt-delete-syscode', type='danger', underline=True),
                fac.AntdText(' 吗？')
            ],
            okText='确定',
            cancelText='取消',
            okButtonProps={'danger': True},
            renderFooter=True
        ),
        
        dcc.Store(id="syscode-store", data=""),
        dcc.Store(id="loading-text-store", data=""),  # 新增：存储加载提示文本
        html.Div(id='current-edit-task-syscode', style={'display': 'none'}),  # 存储当前编辑的任务系统编码
        html.Div(id='task-message', style={'marginTop': '16px'})  # 任务操作消息提示
    ]

# 处理编辑和详情按钮点击
@app.callback(
    [
        # 编辑任务弹窗
        Output('task-mgmt-update-modal', 'visible'),
        Output('task-mgmt-update-syscode', 'children'),
        Output('task-mgmt-update-infotype', 'value'),
        Output('task-mgmt-update-taskdate', 'value'),
        Output('task-mgmt-update-infotext', 'value'),
        # 删除确认弹窗
        Output('task-mgmt-delete-affirm-modal', 'visible'),
        Output('task-mgmt-delete-syscode', 'children'),
        # 详情抽屉（保留接口，但当前不使用）
        Output('drawer_basic_demo', 'visible'),
        Output('res-table', 'data', allow_duplicate=True),
        Output('res-table-loading', 'spinning'),
    ],
    Input('table-click-event-demo', 'nClicksButton'),
    State('table-click-event-demo', 'clickedCustom'),
    prevent_initial_call=True,
)
def update_detail_task(nClicksButton, clickedCustom: str):
    """触发更新和详情弹窗显示"""
    syscode = clickedCustom.split(':')[1]
    if clickedCustom.startswith('update:'):
        task_info = dao_sys.get_task_info_by_syscode(syscode)
        if task_info:
            return [
                True,  # 打开编辑
                task_info['syscode'],
                task_info['infotype'],
                task_info['taskdate'],
                task_info.get('infotext', ''),
                False,  # 删除弹窗关闭
                dash.no_update,
                False,  # 抽屉关闭
                dash.no_update,
                dash.no_update,
            ]
    elif clickedCustom.startswith('delete:'):
        # 打开删除确认弹窗
        return [
            False,  # 不打开编辑
            dash.no_update,
            dash.no_update,
            dash.no_update,
            dash.no_update,
            True,  # 打开删除弹窗
            syscode,  # 显示待删除syscode
            False,  # 抽屉关闭
            dash.no_update,
            dash.no_update,
        ]
    return [dash.no_update] * 10


# 更新任务
@app.callback(
    Output('table-click-event-demo', 'data', allow_duplicate=True),
    Input('task-mgmt-update-modal', 'okCounts'),
    [
        State('task-mgmt-update-syscode', 'children'),
        State('task-mgmt-update-infotype', 'value'),
        State('task-mgmt-update-taskdate', 'value'),
        State('task-mgmt-update-infotext', 'value'),
    ],
    prevent_initial_call=True,
)
def update_task(okCounts, syscode, infotype, taskdate, infotext):
    if not syscode or not infotype or not taskdate:
        from dash_components import MessageManager
        MessageManager.warning(content='请填写所有必填项！')
        return dash.no_update
    
    success = dao_sys.update_task_info(
        syscode=syscode,
        infotype=infotype.strip(),
        taskdate=taskdate.strip(),
        infotext=(infotext or '').strip()
    )
    
    if success:
        from dash_components import MessageManager
        MessageManager.success(content='任务更新成功！')
        data = dao_sys.get_sys_state_data()
        return [
            {
                'key': i['syscode'],
                **i,
                'operation': [
                    {
                        'content': t__default('编辑'),
                        'type': 'primary',
                        'custom': 'update:' + i['syscode'],
                    },
                    {
                        'content': t__default('删除'),
                        'type': 'primary',
                        'custom': 'delete:' + i['syscode'],
                        'danger': True,
                    },
                ],
            }
            for i in data
        ]
    else:
        from dash_components import MessageManager
        MessageManager.warning(content='任务更新失败！')
        return dash.no_update

# 删除任务
@app.callback(
    Output('table-click-event-demo', 'data', allow_duplicate=True),
    Input('task-mgmt-delete-affirm-modal', 'okCounts'),
    State('task-mgmt-delete-syscode', 'children'),
    prevent_initial_call=True,
)
def delete_task(okCounts, syscode):
    from dash_components import MessageManager
    if not syscode:
        MessageManager.warning(content='未找到要删除的记录')
        return dash.no_update
    try:
        rt = dao_sys.delete_task_info(syscode)
    except Exception:
        rt = False
    if rt:
        MessageManager.success(content='删除成功')
        data = dao_sys.get_sys_state_data()
        return [
            {
                'key': i['syscode'],
                **i,
                'operation': [
                    {
                        'content': t__default('编辑'),
                        'type': 'primary',
                        'custom': 'update:' + i['syscode'],
                    },
                    {
                        'content': t__default('删除'),
                        'type': 'primary',
                        'custom': 'delete:' + i['syscode'],
                        'danger': True,
                    },
                ],
            }
            for i in data
        ]
    else:
        MessageManager.warning(content='删除失败')
        return dash.no_update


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
