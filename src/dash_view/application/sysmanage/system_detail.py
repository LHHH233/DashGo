from common.utilities.util_menu_access import MenuAccess
import feffery_utils_components as fuc
import feffery_antd_components as fac
from common.utilities.util_logger import Log
from dash import html, dcc
from dash_components import Card, Table
from i18n import t__default
from database.sql_db.dao import dao_sys

# 二级菜单的标题、图标和显示顺序
title = '系统详情'
icon = None
order = 4
logger = Log.get_logger(__name__)

access_metas = ('系统详情-页面',)


def render_content(menu_access: MenuAccess, **kwargs):
    """渲染系统详情页面内容"""
    # 从URL参数中获取系统编码和系统名称
    syscode = kwargs.get('syscode', '')
    sysname = kwargs.get('sysname', '系统详情')
    default_page_size = 20
    
    if not syscode:
        return [
            Card(
                fac.AntdAlert(
                    message='错误',
                    description='未提供系统编码参数',
                    type='error',
                    showIcon=True
                ),
                style={'width': '100%'},
            )
        ]
    
    # 仅获取第一页数据与总数（服务端分页）
    total_count, page_data = dao_sys.get_sys_info_data(syscode=syscode, pageno=0, rows=default_page_size)
    
    def color_for_infotype(value: str) -> str:
        key = str(value or '').strip().lower()
        if key in ['info', '信息', 'i']:
            return '#52c41a'  # 绿
        if key in ['task', 't']:
            return '#52c41a'  # 绿
        if key in ['warning', 'warn', 'w']:
            return '#faad14'  # 黄
        if key in ['error', 'e']:
            return '#ff4d4f'  # 红
        return '#d9d9d9'

    return [
        # 存储syscode供回调使用
        dcc.Store(id='system-detail-syscode-store', data=syscode),
        
        # 页面标题
        Card(
            fac.AntdTitle(
                f'{sysname} ({syscode}) 系统详情',
                level=3,
                style={'marginBottom': '20px'}
            ),
            style={'width': '100%', 'marginBottom': '20px'},
        ),
        
        # 系统详情表格
        Card(
            Table(
                id='system-detail-table',
                columns=[
                    {'title': '时间', 'dataIndex': 'infotime', 'width': '15%'},
                    {'title': '信息类型', 'dataIndex': 'infotype', 'width': '15%'},
                    {'title': '消息内容', 'dataIndex': 'infotext', 'width': '70%'},
                ],
                data=[
                    {
                        'key': f"{i['infotime']}_{i['infotype']}_{idx}",
                        'infotime': i['infotime'],
                        'infotype': fac.AntdSpace([
                            html.Span(style={
                                'display': 'inline-block',
                                'width': '10px',
                                'height': '10px',
                                'borderRadius': '50%',
                                'backgroundColor': color_for_infotype(i.get('infotype')),
                                'boxShadow': '0 0 0 2px rgba(255, 255, 255, 0.45)'
                            }),
                            fac.AntdText(i['infotype'])
                        ], align='center', size='small'),
                        'infotext': i['infotext'],
                    }
                    for idx, i in enumerate(page_data)
                ],
                # 禁用表格自带分页，仅使用下方受控分页器
                pagination=False,
            ),
            style={'width': '100%'},
        ),
        # 分页器（受控，触发后端分页）
        Card(
            fac.AntdPagination(
                id='system-detail-pagination',
                current=1,
                pageSize=default_page_size,
                total=total_count,
                showSizeChanger=False,
                showQuickJumper=True,
            ),  
            style={'width': '100%', 'marginTop': '10px'},
        ),
        
        # 数据统计信息
        Card(
            fac.AntdDescriptions(
                items=[
                    {
                        'label': '系统编码',
                        'children': syscode
                    },
                    {
                        'label': '系统名称',
                        'children': sysname
                    },
                    {
                        'label': '总记录数',
                        'children': total_count
                    },
                    {
                        'label': '最新更新时间',
                        'children': page_data[0]['infotime'] if page_data else '无数据'
                    }
                ],
                column=4,
                bordered=True,
                size='small'
            ),
            style={'width': '100%', 'marginTop': '20px'},
        ),
    ]
