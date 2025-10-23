from common.utilities.util_logger import Log
from dash import html, Input, Output, State
import feffery_antd_components as fac
from database.sql_db.dao import dao_sys
from server import app
import dash
from dash import ctx, set_props
from urllib.parse import quote
from dash_components import Card, Table
from i18n import t__default

title = '系统参数管理'
icon = None
order = 1
logger = Log.get_logger(__name__)

# 权限注册
access_metas = (
    '系统参数管理-页面',
)


def render_content(menu_access, **kwargs):
    # 初始数据加载
    initial_data = dao_sys.get_para_list()

    return html.Div(
        [
            # 搜索栏
            fac.AntdRow(
                [
                    fac.AntdCol(
                        fac.AntdSpace(
                            [
                                fac.AntdInput(id='host-input', placeholder='主机', allowClear=True, style={'width': 200}),
                                fac.AntdInput(id='syspara-input', placeholder='参数名称', allowClear=True, style={'width': 200}),
                                fac.AntdButton('搜索', id='search-para-button', type='primary')
                            ]
                        ),
                        span=18
                    ),
                    fac.AntdCol(
                        fac.AntdButton('新增参数', id='add-para-button', type='dashed', variant='solid', color='primary'),
                        span=6,
                        style={'textAlign': 'right'}
                    )
                ],
                style={'marginBottom': '16px'}
            ),
             
            # 表格
            Card(
                Table(
                    id='para-table',
                    columns=[
                        {'title': '行号', 'dataIndex': 'row_number', 'width': '8%'},
                        {'title': '主机', 'dataIndex': 'host', 'width': '20%'},
                        {'title': '参数名称', 'dataIndex': 'syspara', 'width': '20%'},
                        {'title': '参数值', 'dataIndex': 'paravalue', 'width': '20%'},
                        {'title': '备注', 'dataIndex': 'remark', 'width': '20%'},
                        {'title': t__default('操作'), 'dataIndex': 'operation', 'renderOptions': {'renderType': 'button'}, 'width': '12%'},
                    ],
                    data=[
                        {
                            'key': i['id'],
                            'row_number': idx + 1,
                            **i,
                            'operation': [
                                {
                                    'content': t__default('编辑'),
                                    'type': 'primary',
                                    'custom': 'update:' + i['id'],
                                },
                                {
                                    'content': t__default('删除'),
                                    'type': 'primary',
                                    'custom': 'delete:' + i['id'],
                                    'danger': True,
                                },
                            ],
                        }
                        for idx, i in enumerate(initial_data)
                    ],
                    pageSize=30,
                ),
                style={'width': '100%'},
            ),
            
            # 新增参数表单
            fac.AntdModal(
                id='add-para-modal',
                title='新增参数',
                visible=False,
                children=[
                    fac.AntdForm(
                        [
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-host-input', placeholder='192.168.1.100', allowClear=True),
                                label='主机',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-syspara-input', placeholder='max_connections', allowClear=True),
                                label='参数名称',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-paravalue-input', placeholder='1000', allowClear=True),
                                label='参数值',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-remark-input', placeholder='备注', allowClear=True),
                                label='备注'
                            )
                        ],
                        layout='vertical',
                        id='add-para-form'
                    ),
                    fac.AntdSpace(
                        [
                            # 提交按钮
                            fac.AntdButton('提交', id='submit-add-para-button', type='primary'),
                            # 两个按钮间隔开
                            fac.AntdButton(
                                '重置',
                                id='reset-add-para-button',
                                type='default',
                            ),
                            fac.AntdButton('取消', id='cancel-add-para-button')
                        ],
                        direction='horizontal',
                        style={'marginTop': '16px', 'justifyContent': 'flex-end'}
                    )
                ]
            ),

            # 编辑参数表单
            fac.AntdModal(
                id='para-mgmt-update-modal',
                title='编辑参数',
                visible=False,
                children=[
                    fac.AntdForm(
                        [
                            fac.AntdFormItem(
                                fac.AntdText(id='para-mgmt-update-id'),
                                label='ID'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='para-mgmt-update-host', placeholder='192.168.1.100', allowClear=True),
                                label='主机',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='para-mgmt-update-syspara', placeholder='max_connections', allowClear=True),
                                label='参数名称',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='para-mgmt-update-paravalue', placeholder='1000', allowClear=True),
                                label='参数值',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='para-mgmt-update-remark', placeholder='备注', allowClear=True),
                                label='备注'
                            ),
                        ],
                        layout='vertical',
                        id='edit-para-form'
                    )
                ],
                okText='确定',
                cancelText='取消',
                renderFooter=True
            ),

            # 删除确认对话框
            fac.AntdModal(
                id='para-mgmt-delete-affirm-modal',
                title='确认删除',
                visible=False,
                children=[
                    fac.AntdText('您确定要删除参数 '),
                    fac.AntdText(id='para-mgmt-delete-syspara', type='danger', underline=True),
                    fac.AntdText(' 吗？')
                ],
                okText='确定',
                cancelText='取消',
                okButtonProps={'danger': True},
                renderFooter=True
            ),

        ]
    )


# 处理编辑和删除按钮点击
@app.callback(
    [
        # 删除参数弹窗
        Output('para-mgmt-delete-affirm-modal', 'visible'),
        Output('para-mgmt-delete-syspara', 'children'),
        # 更新参数弹窗
        Output('para-mgmt-update-modal', 'visible'),
        Output('para-mgmt-update-id', 'children'),
        Output('para-mgmt-update-host', 'value'),
        Output('para-mgmt-update-syspara', 'value'),
        Output('para-mgmt-update-paravalue', 'value'),
        Output('para-mgmt-update-remark', 'value'),
    ],
    Input('para-table', 'nClicksButton'),
    State('para-table', 'clickedCustom'),
    prevent_initial_call=True,
)
def update_delete_para(nClicksButton, clickedCustom: str):
    """触发更新和删除弹窗显示"""
    para_id = clickedCustom.split(':')[1]
    if clickedCustom.startswith('delete:'):
        # 获取参数名称用于显示
        para_info = dao_sys.get_para_by_id(para_id)
        para_name = para_info.get('syspara', '未知参数') if para_info else '未知参数'
        return [
            True,
            para_name,
        ] + [dash.no_update] * 6
    elif clickedCustom.startswith('update:'):
        para_info = dao_sys.get_para_by_id(para_id)
        if para_info:
            return [dash.no_update] * 2 + [
                True,
                para_info['id'],
                para_info['host'],
                para_info['syspara'],
                para_info['paravalue'],
                para_info.get('remark', ''),
            ]
    return [dash.no_update] * 8


# 更新参数
@app.callback(
    Output('para-table', 'data', allow_duplicate=True),
    Input('para-mgmt-update-modal', 'okCounts'),
    [
        State('para-mgmt-update-id', 'children'),
        State('para-mgmt-update-host', 'value'),
        State('para-mgmt-update-syspara', 'value'),
        State('para-mgmt-update-paravalue', 'value'),
        State('para-mgmt-update-remark', 'value'),
    ],
    prevent_initial_call=True,
)
def update_para(okCounts, para_id, host, syspara, paravalue, remark):
    if not para_id or not host or not syspara or not paravalue:
        from dash_components import MessageManager
        MessageManager.warning(content='请填写所有必填项！')
        return dash.no_update
    
    success = dao_sys.update_para(
        id=para_id,
        host=host.strip(),
        syspara=syspara.strip(),
        paravalue=paravalue.strip(),
        remark=(remark or '').strip()
    )
    
    if success:
        from dash_components import MessageManager
        MessageManager.success(content='参数更新成功！')
        initial_data = dao_sys.get_para_list()
        return [
            {
                'key': i['id'],
                'row_number': idx + 1,
                **i,
                'operation': [
                    {
                        'content': t__default('编辑'),
                        'type': 'primary',
                        'custom': 'update:' + i['id'],
                    },
                    {
                        'content': t__default('删除'),
                        'type': 'primary',
                        'custom': 'delete:' + i['id'],
                        'danger': True,
                    },
                ],
            }
            for idx, i in enumerate(initial_data)
        ]
    else:
        from dash_components import MessageManager
        MessageManager.warning(content='参数更新失败！')
        return dash.no_update


# 删除参数
@app.callback(
    Output('para-table', 'data', allow_duplicate=True),
    Input('para-mgmt-delete-affirm-modal', 'okCounts'),
    State('para-mgmt-delete-syspara', 'children'),
    prevent_initial_call=True,
)
def delete_para(okCounts, para_name):
    """删除参数"""
    # 需要通过参数名称找到对应的ID
    para_list = dao_sys.get_para_list()
    para_id = None
    for para in para_list:
        if para['syspara'] == para_name:
            para_id = para['id']
            break
    
    if not para_id:
        from dash_components import MessageManager
        MessageManager.warning(content='未找到要删除的参数！')
        return dash.no_update
    
    success = dao_sys.delete_para(para_id)
    if success:
        from dash_components import MessageManager
        MessageManager.success(content='参数删除成功！')
        initial_data = dao_sys.get_para_list()
        return [
            {
                'key': i['id'],
                'row_number': idx + 1,
                **i,
                'operation': [
                    {
                        'content': t__default('编辑'),
                        'type': 'primary',
                        'custom': 'update:' + i['id'],
                    },
                    {
                        'content': t__default('删除'),
                        'type': 'primary',
                        'custom': 'delete:' + i['id'],
                        'danger': True,
                    },
                ],
            }
            for idx, i in enumerate(initial_data)
        ]
    else:
        from dash_components import MessageManager
        MessageManager.warning(content='参数删除失败！')
        return dash.no_update


# 搜索功能
@app.callback(
    Output('para-table', 'data', allow_duplicate=True),
    Input('search-para-button', 'nClicks'),
    [
        State('host-input', 'value'),
        State('syspara-input', 'value'),
    ],
    prevent_initial_call=True,
)
def search_para(nClicks, search_host, search_syspara):
    """搜索参数"""
    data = dao_sys.get_para_list(
        host=search_host or '',
        syspara=search_syspara or ''
    )
    return [
        {
            'key': i['id'],
            'row_number': idx + 1,
            **i,
            'operation': [
                {
                    'content': t__default('编辑'),
                    'type': 'primary',
                    'custom': 'update:' + i['id'],
                },
                {
                    'content': t__default('删除'),
                    'type': 'primary',
                    'custom': 'delete:' + i['id'],
                    'danger': True,
                },
            ],
        }
        for idx, i in enumerate(data)
    ]


# 新增参数按钮回调（打开新增弹窗）
@app.callback(
    Output('add-para-modal', 'visible', allow_duplicate=True),
    Input('add-para-button', 'nClicks'),
    prevent_initial_call=True,
)
def open_add_para_modal(nClicks):
    return True


# 新增参数-重置按钮：清空表单
@app.callback(
    [
        Output('new-host-input', 'value', allow_duplicate=True),
        Output('new-syspara-input', 'value', allow_duplicate=True),
        Output('new-paravalue-input', 'value', allow_duplicate=True),
        Output('new-remark-input', 'value', allow_duplicate=True),
    ],
    Input('reset-add-para-button', 'nClicks'),
    prevent_initial_call=True,
)
def reset_add_para_form(nClicks):
    # 恢复到初始空值
    return [
        '',   # new-host-input
        '',   # new-syspara-input
        '',   # new-paravalue-input
        '',   # new-remark-input
    ]


# 新增参数-取消按钮：关闭弹窗
@app.callback(
    Output('add-para-modal', 'visible', allow_duplicate=True),
    Input('cancel-add-para-button', 'nClicks'),
    prevent_initial_call=True,
)
def cancel_add_para(nClicks):
    return False


# 新增参数提交（点击新增弹窗的"提交"按钮）
@app.callback(
    Output('add-para-modal', 'visible', allow_duplicate=True),
    Output('para-table', 'data', allow_duplicate=True),
    Input('submit-add-para-button', 'nClicks'),
    State('new-host-input', 'value'),
    State('new-syspara-input', 'value'),
    State('new-paravalue-input', 'value'),
    State('new-remark-input', 'value'),
    prevent_initial_call=True,
)
def submit_add_para(nClicks, host, syspara, paravalue, remark):
    from dash_components import MessageManager
    if not nClicks:
        return dash.no_update, dash.no_update
    if not host or not syspara or not paravalue:
        MessageManager.warning(content='请填写所有必填项！')
        return dash.no_update, dash.no_update
    
    ok = dao_sys.insert_para(
        host=host.strip(),
        syspara=syspara.strip(),
        paravalue=paravalue.strip(),
        remark=(remark or '').strip()
    )
    if not ok:
        MessageManager.warning(content='参数添加失败！')
        return dash.no_update, dash.no_update
    MessageManager.success(content='新增参数成功！')
    initial_data = dao_sys.get_para_list()
    return False, [
        {
            'key': i['id'],
            'row_number': idx + 1,
            **i,
            'operation': [
                {
                    'content': t__default('编辑'),
                    'type': 'primary',
                    'custom': 'update:' + i['id'],
                },
                {
                    'content': t__default('删除'),
                    'type': 'primary',
                    'custom': 'delete:' + i['id'],
                    'danger': True,
                },
            ],
        }
        for idx, i in enumerate(initial_data)
    ]
