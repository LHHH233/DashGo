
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
import re
title='系统管理'
icon= None
order=2
logger= Log.get_logger(__name__)

# 状态码到展示文案的映射
FLAG_LABELS = {
    '0': '系统任务',
    '1': '优先任务',
    '2': '普通任务',
    '99': '任务停用',
}

# 启用状态到展示文案的映射
ENABLED_LABELS = {
    True: '启用',
    False: '禁用',
    '1': '启用',
    '0': '禁用',
    't': '启用',
    'f': '禁用',
}

# 调度类型到展示文案的映射
SCHEDULE_TYPE_LABELS = {
    'interval': '间隔调度',
    'cron': 'Cron调度',
    'date': '定时调度',
}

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
            Card(
                Table(
                id='syscode-table',
                columns=[
                    {'title': '系统编码', 'dataIndex': 'syscode'},
                    {'title': '模块名称', 'dataIndex': 'sysname'},
                    {'title': '运行程序', 'dataIndex': 'launch'},
                    {'title': '主机ip地址', 'dataIndex': 'host'},
                    {'title': '模块状态', 'dataIndex': 'flag_label'},
                    {'title': '是否启用', 'dataIndex': 'enabled_label'},
                    {'title': '调度类型', 'dataIndex': 'schedule_type_label'},
                    {'title': '调度参数', 'dataIndex': 'schedule_param'},
                    {'title': '备注', 'dataIndex': 'remark'},
                    {'title': t__default('操作'), 'dataIndex': 'operation', 'renderOptions': {'renderType': 'button'}},
                    ],
                    data=[
                        {
                            'key': i['syscode'],
                            **i,
                            'flag_label': FLAG_LABELS.get(str(i.get('flag', '')) , str(i.get('flag', ''))),
                            'enabled_label': ENABLED_LABELS.get(i.get('enabled', True), '启用'),
                            'schedule_type_label': SCHEDULE_TYPE_LABELS.get(str(i.get('schedule_type', 'interval')), '间隔调度'),
                            'schedule_param': (
                                f"{i.get('interval_seconds', '')} 秒" if str(i.get('schedule_type', '')) == 'interval' else (
                                    i.get('cron_expr', '') if str(i.get('schedule_type', '')) == 'cron' else (
                                        i.get('run_at', '') if str(i.get('schedule_type', '')) == 'date' else ''
                                    )
                                )
                            ),
                            'operation': [
                                {
                                    'content': '详情',
                                    'type': 'primary',
                                    'custom': f"detail:{i['syscode']}:{i['sysname']}",
                                },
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
                        for i in initial_data
                    ],
                    pageSize=30,
                ),
                style={'width': '100%'},
            ),
            # 详情跳转容器（隐藏）
            html.Div(id='detail-redirect-container', style={'display': 'none'}),
            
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
                                label='系统编码',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-sysname-input', placeholder='WRF模型运算', allowClear=True),
                                label='模块名称',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-launch-input', placeholder='wrf_run.py', allowClear=True),
                                label='运行程序',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-host-input', placeholder='**.**.**.**', allowClear=True),
                                label='主机ip地址',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdSelect(
                                    id='new-flag-select',
                                    options=[
                                        {'label': '系统任务', 'value': '0'},
                                        {'label': '优先任务', 'value': '1'},
                                        {'label': '普通任务', 'value': '2'},
                                        {'label': '任务停用', 'value': '99'},
                                    ],
                                    placeholder='请选择模块状态',
                                    defaultValue='99'
                                ),
                                label='模块状态',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdRadioGroup(
                                    id='new-enabled-radio',
                                    options=[
                                        {'label': '启用', 'value': '1'},
                                        {'label': '禁用', 'value': '0'},
                                    ],
                                    defaultValue='1'
                                ),
                                label='是否启用',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdSelect(
                                    id='new-schedule-type-select',
                                    options=[
                                        {'label': '间隔调度', 'value': 'interval'},
                                        {'label': 'Cron调度', 'value': 'cron'},
                                        {'label': '定时调度', 'value': 'date'},
                                    ],
                                    placeholder='请选择调度类型'
                                ),
                                label='调度类型',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-interval-seconds-input', placeholder='120', allowClear=True),
                                id='new-interval-seconds-form',
                                label='间隔秒数',
                                help='调度类型为间隔调度时必填'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-cron-expr-input', placeholder='*/10 * * * *', allowClear=True),
                                id='new-cron-expr-form',
                                label='Cron表达式',
                                help='调度类型为Cron调度时必填'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-run-at-input', placeholder='20251231235959', allowClear=True),
                                id='new-run-at-form',
                                label='运行时间',
                                help='调度类型为定时调度时必填，格式：YYYYMMDDHHMMSS'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='new-misfire-grace-input', placeholder='300', allowClear=True),
                                label='错失容忍秒数',
                                help='任务错失执行的容忍时间（秒）'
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

            # 编辑模块表单
            fac.AntdModal(
                id='sys-mgmt-update-modal',
                title='编辑模块',
                visible=False,
                children=[
                    fac.AntdForm(
                        [
                            fac.AntdFormItem(
                                fac.AntdText(id='sys-mgmt-update-syscode'),
                                label='系统编码'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='sys-mgmt-update-sysname', placeholder='WRF模型运算', allowClear=True),
                                label='模块名称',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='sys-mgmt-update-launch', placeholder='wrf_run.py', allowClear=True),
                                label='运行程序',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='sys-mgmt-update-host', placeholder='**.**.**.**', allowClear=True),
                                label='主机ip地址',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdSelect(
                                    id='sys-mgmt-update-flag',
                                    options=[
                                        {'label': '系统任务', 'value': '0'},
                                        {'label': '优先任务', 'value': '1'},
                                        {'label': '普通任务', 'value': '2'},
                                        {'label': '任务停用', 'value': '99'},
                                    ],
                                    placeholder='请选择模块状态'
                                ),
                                label='模块状态',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdRadioGroup(
                                    id='sys-mgmt-update-enabled',
                                    options=[
                                        {'label': '启用', 'value': '1'},
                                        {'label': '禁用', 'value': '0'},
                                    ]
                                ),
                                label='是否启用',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdSelect(
                                    id='sys-mgmt-update-schedule-type',
                                    options=[
                                        {'label': '间隔调度', 'value': 'interval'},
                                        {'label': 'Cron调度', 'value': 'cron'},
                                        {'label': '定时调度', 'value': 'date'},
                                    ],
                                    placeholder='请选择调度类型'
                                ),
                                label='调度类型',
                                required=True
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='sys-mgmt-update-interval-seconds', placeholder='120', allowClear=True),
                                id='sys-mgmt-update-interval-seconds-form',
                                label='间隔秒数',
                                help='调度类型为间隔调度时必填'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='sys-mgmt-update-cron-expr', placeholder='*/10 * * * *', allowClear=True),
                                id='sys-mgmt-update-cron-expr-form',
                                label='Cron表达式',
                                help='调度类型为Cron调度时必填'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='sys-mgmt-update-run-at', placeholder='20251231235959', allowClear=True),
                                id='sys-mgmt-update-run-at-form',
                                label='运行时间',
                                help='调度类型为定时调度时必填，格式：YYYYMMDDHHMMSS'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='sys-mgmt-update-misfire-grace', placeholder='300', allowClear=True),
                                label='错失容忍秒数',
                                help='任务错失执行的容忍时间（秒）'
                            ),
                            fac.AntdFormItem(
                                fac.AntdInput(id='sys-mgmt-update-remark', placeholder='备注', allowClear=True),
                                label='备注'
                            ),
                            fac.AntdFormItem(
                                fac.AntdSelect(
                                    id='sys-mgmt-update-cancel-requested',
                                    options=[
                                        {'label': '运行', 'value': '0'},
                                        {'label': '停止', 'value': '1'},
                                    ],
                                    placeholder='请选择运行状态'
                                ),
                                label='运行状态',
                                required=True
                            ),
                        ],
                        layout='vertical',
                        id='edit-module-form'
                    )
                ],
                okText='确定',
                cancelText='取消',
                renderFooter=True
            ),

            # 删除确认对话框
            fac.AntdModal(
                id='sys-mgmt-delete-affirm-modal',
                title='确认删除',
                visible=False,
                children=[
                    fac.AntdText('您确定要删除模块 '),
                    fac.AntdText(id='sys-mgmt-delete-syscode', type='danger', underline=True),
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
        # 删除模块弹窗
        Output('sys-mgmt-delete-affirm-modal', 'visible'),
        Output('sys-mgmt-delete-syscode', 'children'),
        # 更新模块弹窗
        Output('sys-mgmt-update-modal', 'visible'),
        Output('sys-mgmt-update-syscode', 'children'),
        Output('sys-mgmt-update-sysname', 'value'),
        Output('sys-mgmt-update-launch', 'value'),
        Output('sys-mgmt-update-host', 'value'),
        Output('sys-mgmt-update-remark', 'value'),
        Output('sys-mgmt-update-flag', 'value'),
        Output('sys-mgmt-update-enabled', 'value'),
        Output('sys-mgmt-update-schedule-type', 'value'),
        Output('sys-mgmt-update-interval-seconds', 'value'),
        Output('sys-mgmt-update-cron-expr', 'value'),
        Output('sys-mgmt-update-run-at', 'value'),
        Output('sys-mgmt-update-misfire-grace', 'value'),
        Output('sys-mgmt-update-cancel-requested', 'value'),
    ],
    Input('syscode-table', 'nClicksButton'),
    State('syscode-table', 'clickedCustom'),
    prevent_initial_call=True,
)
def update_delete_sys(nClicksButton, clickedCustom: str):
    """触发更新和删除弹窗显示"""
    syscode = clickedCustom.split(':')[1]
    if clickedCustom.startswith('delete:'):
        return [
            True,
            syscode,
        ] + [dash.no_update] * 14
    elif clickedCustom.startswith('detail:'):
        # detail:<syscode>:<sysname>
        try:
            parts = clickedCustom.split(':')
            syscode = parts[1]
            sysname = parts[2] if len(parts) >= 3 else '未知系统'
            encoded_syscode = quote(syscode)
            encoded_sysname = quote(sysname)
            pathname = '/sysmanage/system_detail'
            search = f"?syscode={encoded_syscode}&sysname={encoded_sysname}"
            set_props('main-dcc-url', {'pathname': pathname, 'search': search})
        except Exception:
            pass
        return [dash.no_update] * 16
    elif clickedCustom.startswith('update:'):
        module_info = dao_sys.get_syscode_by_code(syscode)
        if module_info:
            return [dash.no_update] * 2 + [
                True,
                module_info['syscode'],
                module_info['sysname'],
                module_info['launch'],
                module_info['host'],
                module_info.get('remark', ''),
                str(module_info.get('flag', '') or ''),
                ('1' if module_info.get('enabled', True) in (True, '1', 't', 1) else '0'),
                str(module_info.get('schedule_type', 'interval') or 'interval'),
                str(module_info.get('interval_seconds', '') or ''),
                str(module_info.get('cron_expr', '') or ''),
                str(module_info.get('run_at', '') or ''),
                str(module_info.get('misfire_grace_seconds', '') or ''),
                ('1' if module_info.get('cancel_requested', False) else '0'),
            ]
    return [dash.no_update] * 16


# 更新模块
@app.callback(
    Output('syscode-table', 'data', allow_duplicate=True),
    Input('sys-mgmt-update-modal', 'okCounts'),
    [
        State('sys-mgmt-update-syscode', 'children'),
        State('sys-mgmt-update-sysname', 'value'),
        State('sys-mgmt-update-launch', 'value'),
        State('sys-mgmt-update-host', 'value'),
        State('sys-mgmt-update-remark', 'value'),
        State('sys-mgmt-update-flag', 'value'),
        State('sys-mgmt-update-enabled', 'value'),
        State('sys-mgmt-update-schedule-type', 'value'),
        State('sys-mgmt-update-interval-seconds', 'value'),
        State('sys-mgmt-update-cron-expr', 'value'),
        State('sys-mgmt-update-run-at', 'value'),
        State('sys-mgmt-update-misfire-grace', 'value'),
        State('sys-mgmt-update-cancel-requested', 'value'),
    ],
    prevent_initial_call=True,
)
def update_sys(okCounts, syscode, sysname, launch, host, remark, flag, enabled, schedule_type, interval_seconds, cron_expr, run_at, misfire_grace, cancel_requested):
    if not syscode or not sysname or not launch or not host or not flag or enabled is None or not schedule_type:
        from dash_components import MessageManager
        MessageManager.warning(content='请填写所有必填项！')
        return dash.no_update
    
    # 验证调度类型相关的必填字段
    if schedule_type == 'interval' and not interval_seconds:
        from dash_components import MessageManager
        MessageManager.warning(content='间隔调度类型必须填写间隔秒数！')
        return dash.no_update
    
    if schedule_type == 'cron' and not cron_expr:
        from dash_components import MessageManager
        MessageManager.warning(content='Cron调度类型必须填写Cron表达式！')
        return dash.no_update
    
    if schedule_type == 'date' and not run_at:
        from dash_components import MessageManager
        MessageManager.warning(content='定时调度类型必须填写运行时间！')
        return dash.no_update
    # 校验date格式：14位纯数字 YYYYMMDDHHMMSS
    if schedule_type == 'date' and run_at and not re.fullmatch(r"\d{14}", str(run_at).strip()):
        from dash_components import MessageManager
        MessageManager.warning(content='运行时间格式错误，应为14位数字：YYYYMMDDHHMMSS')
        return dash.no_update
    
    success = dao_sys.update_syscode(
        syscode=syscode,
        sysname=sysname.strip(),
        launch=launch.strip(),
        host=host.strip(),
        remark=(remark or '').strip(),
        flag=str(flag),
        enabled=(enabled == '1'),
        schedule_type=str(schedule_type),
        interval_seconds=int(interval_seconds or 0),
        cron_expr=(cron_expr or '').strip(),
        run_at=(run_at or '').strip(),
        misfire_grace_seconds=int(misfire_grace or 300),
        cancel_requested=bool(cancel_requested == '1')
    )
    
    if success:
        from dash_components import MessageManager
        MessageManager.success(content='模块更新成功！')
        initial_data = dao_sys.get_function_list()
        return [
            {
                'key': i['syscode'],
                **i,
                'flag_label': FLAG_LABELS.get(str(i.get('flag', '')) , str(i.get('flag', ''))),
                'enabled_label': ENABLED_LABELS.get(i.get('enabled', True), '启用'),
                'schedule_type_label': SCHEDULE_TYPE_LABELS.get(str(i.get('schedule_type', 'interval')), '间隔调度'),
                'schedule_param': (
                    f"{i.get('interval_seconds', '')} 秒" if str(i.get('schedule_type', '')) == 'interval' else (
                        i.get('cron_expr', '') if str(i.get('schedule_type', '')) == 'cron' else (
                            i.get('run_at', '') if str(i.get('schedule_type', '')) == 'date' else ''
                        )
                    )
                ),
                'operation': [
                    {
                        'content': '详情',
                        'type': 'primary',
                        'custom': 'detail:' + i['syscode'] + ':' + i['sysname'],
                    },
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
            for i in initial_data
        ]
    else:
        from dash_components import MessageManager
        MessageManager.warning(content='模块更新失败！')
        return dash.no_update


# 删除模块
@app.callback(
    Output('syscode-table', 'data', allow_duplicate=True),
    Input('sys-mgmt-delete-affirm-modal', 'okCounts'),
    State('sys-mgmt-delete-syscode', 'children'),
    prevent_initial_call=True,
)
def delete_sys(okCounts, syscode):
    """删除模块"""
    success = dao_sys.delete_syscode(syscode)
    if success:
        from dash_components import MessageManager
        MessageManager.success(content='模块删除成功！')
        initial_data = dao_sys.get_function_list()
        return [
            {
                'key': i['syscode'],
                **i,
                'flag_label': FLAG_LABELS.get(str(i.get('flag', '')) , str(i.get('flag', ''))),
                'enabled_label': ENABLED_LABELS.get(i.get('enabled', True), '启用'),
                'schedule_type_label': SCHEDULE_TYPE_LABELS.get(str(i.get('schedule_type', 'interval')), '间隔调度'),
                'schedule_param': (
                    f"{i.get('interval_seconds', '')} 秒" if str(i.get('schedule_type', '')) == 'interval' else (
                        i.get('cron_expr', '') if str(i.get('schedule_type', '')) == 'cron' else (
                            i.get('run_at', '') if str(i.get('schedule_type', '')) == 'date' else ''
                        )
                    )
                ),
                'operation': [
                    {
                        'content': '详情',
                        'type': 'primary',
                        'custom': 'detail:' + i['syscode'] + ':' + i['sysname'],
                    },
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
            for i in initial_data
        ]
    else:
        from dash_components import MessageManager
        MessageManager.warning(content='模块删除失败！')
        return dash.no_update


# 新增模块
@app.callback(
    Output('syscode-table', 'data', allow_duplicate=True),
    Input('add-module-modal', 'okCounts'),
    [
    State('new-syscode-input', 'value'),
    State('new-sysname-input', 'value'),
    State('new-launch-input', 'value'),
    State('new-host-input', 'value'),
    State('new-remark-input', 'value'),
    State('new-flag-select', 'value'),
    State('new-enabled-radio', 'value'),
    State('new-schedule-type-select', 'value'),
    State('new-interval-seconds-input', 'value'),
    State('new-cron-expr-input', 'value'),
    State('new-run-at-input', 'value'),
    State('new-misfire-grace-input', 'value'),
    ],
    prevent_initial_call=True,
)
def add_sys(okCounts, syscode, sysname, launch, host, remark, flag, enabled, schedule_type, interval_seconds, cron_expr, run_at, misfire_grace):
    """新增模块"""
    if not syscode or not sysname or not launch or not host or not flag or enabled is None or not schedule_type:
        from dash_components import MessageManager
        MessageManager.warning(content='请填写所有必填项！')
        return dash.no_update
    
    # 验证调度类型相关的必填字段
    if schedule_type == 'interval' and not interval_seconds:
        from dash_components import MessageManager
        MessageManager.warning(content='间隔调度类型必须填写间隔秒数！')
        return dash.no_update
    
    if schedule_type == 'cron' and not cron_expr:
        from dash_components import MessageManager
        MessageManager.warning(content='Cron调度类型必须填写Cron表达式！')
        return dash.no_update
    
    if schedule_type == 'date' and not run_at:
        from dash_components import MessageManager
        MessageManager.warning(content='定时调度类型必须填写运行时间！')
        return dash.no_update
    # 校验date格式：14位纯数字 YYYYMMDDHHMMSS
    if schedule_type == 'date' and run_at and not re.fullmatch(r"\d{14}", str(run_at).strip()):
        from dash_components import MessageManager
        MessageManager.warning(content='运行时间格式错误，应为14位数字：YYYYMMDDHHMMSS')
        return dash.no_update
    
    success = dao_sys.insert_syscode(
        syscode=syscode.strip(),
        sysname=sysname.strip(),
        launch=launch.strip(),
        host=host.strip(),
        remark=(remark or '').strip(),
        flag=str(flag),
        enabled=(enabled == '1'),
        schedule_type=str(schedule_type),
        interval_seconds=int(interval_seconds or 0),
        cron_expr=(cron_expr or '').strip(),
        run_at=(run_at or '').strip(),
        misfire_grace_seconds=int(misfire_grace or 300)
    )
    
    if success:
        from dash_components import MessageManager
        MessageManager.success(content='模块添加成功！')
        initial_data = dao_sys.get_function_list()
        return [
            {
                'key': i['syscode'],
                **i,
                'flag_label': FLAG_LABELS.get(str(i.get('flag', '')) , str(i.get('flag', ''))),
                'enabled_label': ENABLED_LABELS.get(i.get('enabled', True), '启用'),
                'schedule_type_label': SCHEDULE_TYPE_LABELS.get(str(i.get('schedule_type', 'interval')), '间隔调度'),
                'schedule_param': (
                    f"{i.get('interval_seconds', '')} 秒" if str(i.get('schedule_type', '')) == 'interval' else (
                        i.get('cron_expr', '') if str(i.get('schedule_type', '')) == 'cron' else (
                            i.get('run_at', '') if str(i.get('schedule_type', '')) == 'date' else ''
                        )
                    )
                ),
                'operation': [
                    {
                        'content': '详情',
                        'type': 'primary',
                        'custom': 'detail:' + i['syscode'] + ':' + i['sysname'],
                    },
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
            for i in initial_data
        ]
    else:
        from dash_components import MessageManager
        MessageManager.warning(content='系统编码已存在，请更换！')
        return dash.no_update


# 搜索功能
@app.callback(
    Output('syscode-table', 'data', allow_duplicate=True),
    Input('search-button', 'nClicks'),
    [
        State('syscode-input', 'value'),
        State('sysname-input', 'value'),
    ],
    prevent_initial_call=True,
)
def search_sys(nClicks, search_syscode, search_sysname):
    """搜索模块"""
    data = dao_sys.get_function_list(
        syscode=search_syscode or '',
        sysname=search_sysname or ''
     )
    return [
        {
            'key': i['syscode'],
            **i,
            'flag_label': FLAG_LABELS.get(str(i.get('flag', '')) , str(i.get('flag', ''))),
            'enabled_label': ENABLED_LABELS.get(i.get('enabled', True), '启用'),
            'schedule_type_label': SCHEDULE_TYPE_LABELS.get(str(i.get('schedule_type', 'interval')), '间隔调度'),
            'schedule_param': (
                f"{i.get('interval_seconds', '')} 秒" if str(i.get('schedule_type', '')) == 'interval' else (
                    i.get('cron_expr', '') if str(i.get('schedule_type', '')) == 'cron' else (
                        i.get('run_at', '') if str(i.get('schedule_type', '')) == 'date' else ''
                    )
                )
            ),
            'operation': [
                {
                    'content': '详情',
                    'type': 'primary',
                    'custom': 'detail:' + i['syscode'] + ':' + i['sysname'],
                },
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


# 新增模块按钮回调（打开新增弹窗）
@app.callback(
    Output('add-module-modal', 'visible'),
    Input('add-module-button', 'nClicks'),
    prevent_initial_call=True,
)
def open_add_module_modal(nClicks):
    return True

# 新增模块-重置按钮：清空表单
@app.callback(
    [
        Output('new-syscode-input', 'value'),
        Output('new-sysname-input', 'value'),
        Output('new-launch-input', 'value'),
        Output('new-host-input', 'value'),
        Output('new-remark-input', 'value'),
        Output('new-flag-select', 'value'),
        Output('new-enabled-radio', 'value'),
        Output('new-schedule-type-select', 'value'),
        Output('new-interval-seconds-input', 'value'),
        Output('new-cron-expr-input', 'value'),
        Output('new-run-at-input', 'value'),
        Output('new-misfire-grace-input', 'value'),
    ],
    Input('reset-add-module-button', 'nClicks'),
    prevent_initial_call=True,
)
def reset_add_module_form(nClicks):
    # 恢复到初始空值/默认值
    return [
        '',   # new-syscode-input
        '',   # new-sysname-input
        '',   # new-launch-input
        '',   # new-host-input
        '',   # new-remark-input
        '99', # new-flag-select 默认任务停用
        '1',  # new-enabled-radio 默认启用
        None, # new-schedule-type-select 清空选择
        '',   # new-interval-seconds-input
        '',   # new-cron-expr-input
        '',   # new-run-at-input
        '',   # new-misfire-grace-input
    ]

# 新增模块-取消按钮：关闭弹窗
@app.callback(
    Output('add-module-modal', 'visible', allow_duplicate=True),
    Input('cancel-add-module-button', 'nClicks'),
    prevent_initial_call=True,
)
def cancel_add_module(nClicks):
    return False

# 新增模块提交（点击新增弹窗的"提交"按钮）
@app.callback(
    Output('add-module-modal', 'visible', allow_duplicate=True),
    Output('syscode-table', 'data', allow_duplicate=True),
    Input('submit-add-module-button', 'nClicks'),
    State('new-syscode-input', 'value'),
    State('new-sysname-input', 'value'),
    State('new-launch-input', 'value'),
    State('new-host-input', 'value'),
    State('new-remark-input', 'value'),
    State('new-flag-select', 'value'),
    State('new-enabled-radio', 'value'),
    State('new-schedule-type-select', 'value'),
    State('new-interval-seconds-input', 'value'),
    State('new-cron-expr-input', 'value'),
    State('new-run-at-input', 'value'),
    State('new-misfire-grace-input', 'value'),
    prevent_initial_call=True,
)
def submit_add_module(nClicks, syscode, sysname, launch, host, remark, flag, enabled, schedule_type, interval_seconds, cron_expr, run_at, misfire_grace):
    from dash_components import MessageManager
    if not nClicks:
        return dash.no_update, dash.no_update
    if not syscode or not sysname or not launch or not host or not flag or enabled is None or not schedule_type:
        MessageManager.warning(content='请填写所有必填项！')
        return dash.no_update, dash.no_update
    
    # 验证调度类型相关的必填字段
    if schedule_type == 'interval' and not interval_seconds:
        MessageManager.warning(content='间隔调度类型必须填写间隔秒数！')
        return dash.no_update, dash.no_update
    
    if schedule_type == 'cron' and not cron_expr:
        MessageManager.warning(content='Cron调度类型必须填写Cron表达式！')
        return dash.no_update, dash.no_update
    
    if schedule_type == 'date' and not run_at:
        MessageManager.warning(content='定时调度类型必须填写运行时间！')
        return dash.no_update, dash.no_update
    # 校验date格式：14位纯数字 YYYYMMDDHHMMSS
    if schedule_type == 'date' and run_at and not re.fullmatch(r"\d{14}", str(run_at).strip()):
        MessageManager.warning(content='运行时间格式错误，应为14位数字：YYYYMMDDHHMMSS')
        return dash.no_update, dash.no_update
    
    ok = dao_sys.insert_syscode(
        syscode=syscode.strip(),
        sysname=sysname.strip(),
        launch=launch.strip(),
        host=host.strip(),
        remark=(remark or '').strip(),
        flag=str(flag),
        enabled=(enabled == '1'),
        schedule_type=str(schedule_type),
        interval_seconds=int(interval_seconds or 0),
        cron_expr=(cron_expr or '').strip(),
        run_at=(run_at or '').strip(),
        misfire_grace_seconds=int(misfire_grace or 300)
    )
    if not ok:
        MessageManager.warning(content='系统编码已存在，请更换！')
        return dash.no_update, dash.no_update
    MessageManager.success(content='新增模块成功！')
    initial_data = dao_sys.get_function_list()
    return False, [
        {
            'key': i['syscode'],
            **i,
            'flag_label': FLAG_LABELS.get(str(i.get('flag', '')) , str(i.get('flag', ''))),
            'enabled_label': ENABLED_LABELS.get(i.get('enabled', True), '启用'),
            'schedule_type_label': SCHEDULE_TYPE_LABELS.get(str(i.get('schedule_type', 'interval')), '间隔调度'),
            'schedule_param': (
                f"{i.get('interval_seconds', '')} 秒" if str(i.get('schedule_type', '')) == 'interval' else (
                    i.get('cron_expr', '') if str(i.get('schedule_type', '')) == 'cron' else (
                        i.get('run_at', '') if str(i.get('schedule_type', '')) == 'date' else ''
                    )
                )
            ),
            'operation': [
                {
                    'content': '详情',
                    'type': 'primary',
                    'custom': 'detail:' + i['syscode'] + ':' + i['sysname'],
                },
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
        for i in initial_data
    ]

# 根据新增弹窗的调度类型，显示对应参数项
@app.callback(
    [
        Output('new-interval-seconds-form', 'style'),
        Output('new-cron-expr-form', 'style'),
        Output('new-run-at-form', 'style'),
    ],
    Input('new-schedule-type-select', 'value'),
    prevent_initial_call=True,
)
def toggle_new_schedule_param(selected_type):
    def visible(show):
        return None if show else {'display': 'none'}
    return [
        visible(selected_type == 'interval'),
        visible(selected_type == 'cron'),
        visible(selected_type == 'date'),
    ]

# 根据编辑弹窗的调度类型，显示对应参数项
@app.callback(
    [
        Output('sys-mgmt-update-interval-seconds-form', 'style'),
        Output('sys-mgmt-update-cron-expr-form', 'style'),
        Output('sys-mgmt-update-run-at-form', 'style'),
    ],
    Input('sys-mgmt-update-schedule-type', 'value'),
    prevent_initial_call=True,
)
def toggle_update_schedule_param(selected_type):
    def visible(show):
        return None if show else {'display': 'none'}
    return [
        visible(selected_type == 'interval'),
        visible(selected_type == 'cron'),
        visible(selected_type == 'date'),
    ]



