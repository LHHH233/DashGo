
from common.utilities.util_logger import Log
from dash import html, Input, Output, State
import feffery_antd_components as fac
from database.sql_db.dao import dao_sys
from server import app
import dash
from dash import ctx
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
            ),
            
            # 新增模块表单
            fac.AntdModal(
                id='add-module-modal',
                title='新增模块',
                visible=False,
                children=[
                    fac.AntdForm(
                        [
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-syscode-input', placeholder='C001', allowClear=True),
                                label='系统编码'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-sysname-input', placeholder='WRF模型运算', allowClear=True),
                                label='模块名称'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-launch-input', placeholder='wrf_run.py', allowClear=True),
                                label='运行程序'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-host-input', placeholder='**.**.**.**', allowClear=True),
                                label='主机ip地址'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-remark-input', placeholder='备注', allowClear=True),
                                label='备注'
                            )
                        ],
                        layout='vertical',
                        id='add-module-form'
                    ),
                    fac.AntdSpace(
                        [
                            # 提交按钮
                            fac.AntdButton('提交', id='submit-add-module-button', type='primary'),
                            # 两个按钮间隔开
                            fac.AntdButton(
                                '重置',
                                id='reset-add-module-button',
                                type='default',
                                
                            ),
                            fac.AntdButton('取消', id='cancel-add-module-button')
                        ],
                        direction='horizontal',
                        style={'marginTop': '16px', 'justifyContent': 'flex-end'}
                    )
                    
                ]
            ),

            # 新增提示
            html.Div(id='message-basic-demo', style={'marginTop': '16px', 'color': 'red'}),

        ]
    )

@app.callback(
    Output('add-module-modal', 'visible'),
    Output('syscode-table', 'data'),
    Output('message-basic-demo', 'children'),
    Input('add-module-button', 'nClicks'),
    Input('cancel-add-module-button', 'nClicks'),
    Input('submit-add-module-button', 'nClicks'),
    Input('search-button', 'nClicks'),
    State('new-syscode-input', 'value'),
    State('new-sysname-input', 'value'),
    State('new-launch-input', 'value'),
    State('new-host-input', 'value'),
    State('new-remark-input', 'value'),
    State('syscode-input', 'value'),
    State('sysname-input', 'value'),
    prevent_initial_call=True
)
def handle_modal_and_table(
    n_add, n_cancel, n_submit, n_search,
    new_syscode, new_sysname, new_launch, new_host, new_remark,
    search_syscode, search_sysname
):
    triggered_id = ctx.triggered_id

    if triggered_id == 'add-module-button':
        return True, dash.no_update, dash.no_update

    elif triggered_id == 'cancel-add-module-button':
        return False, dash.no_update, dash.no_update

    elif triggered_id == 'submit-add-module-button':
        if not all([new_syscode, new_sysname, new_launch, new_host]):
            return dash.no_update, dash.no_update,fac.AntdMessage(
                content='请填写所有必填项！',
                type='error',
                duration=2
            )
        success=dao_sys.insert_syscode(
            syscode=new_syscode.strip(),
            sysname=new_sysname.strip(),
            launch=new_launch.strip(),
            host=new_host.strip(),
            remark=(new_remark or '').strip()
        )
        if success:
            
            # 重新加载表格数据
            return False, dao_sys.get_function_list(), fac.AntdMessage(
                content='新增模块成功！',
                type='success',
                duration=2
            )
        else:
            return dash.no_update, dash.no_update, fac.AntdMessage(
                content='系统编码已存在，请更换！',
                type='error',
                duration=2
            )

    elif triggered_id == 'search-button':
        data = dao_sys.get_function_list(
            syscode=search_syscode or '',
            sysname=search_sysname or ''
        )
        return dash.no_update, data, dash.no_update

    return dash.no_update, dash.no_update, dash.no_update




# 重置回调
@app.callback(
    Output('new-syscode-input', 'value'),
    Output('new-sysname-input', 'value'),
    Output('new-launch-input', 'value'),
    Output('new-host-input', 'value'),
    Output('new-remark-input', 'value'),
    Input('reset-add-module-button', 'nClicks'),
    prevent_initial_call=True
)
def reset_add_module_form(n):
    return '', '', '', '', ''


