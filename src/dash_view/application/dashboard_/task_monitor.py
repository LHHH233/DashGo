from common.utilities.util_menu_access import MenuAccess
import feffery_utils_components as fuc
import feffery_antd_components as fac
from common.utilities.util_logger import Log
from dash import html, dcc
from dash_components import Card, Table
from i18n import t__default
from database.sql_db.dao import dao_sys
from datetime import datetime, timedelta
import re

# 二级菜单的标题、图标和显示顺序
title = '任务监控'
icon = None
order = 3
logger = Log.get_logger(__name__)

access_metas = ('任务监控-页面',)


def parse_datetime_string(datetime_str: str) -> datetime:
    """解析日期时间字符串，支持多种格式"""
    if not datetime_str or datetime_str.strip() == '' or datetime_str == '未设置':
        return None
    
    datetime_str = datetime_str.strip()
    
    # 尝试多种日期时间格式
    formats = [
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d %H:%M',
        '%Y-%m-%d',
        '%Y/%m/%d %H:%M:%S',
        '%Y/%m/%d %H:%M',
        '%Y/%m/%d',
        '%Y%m%d %H:%M:%S',
        '%Y%m%d %H:%M',
        '%Y%m%d',
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(datetime_str, fmt)
        except ValueError:
            continue
    
    logger.warning(f"无法解析日期时间字符串: {datetime_str}")
    return None


def is_within_one_day(datetime1: datetime, datetime2: datetime) -> bool:
    """判断两个日期时间是否在一天之内"""
    if not datetime1 or not datetime2:
        return False
    
    time_diff = abs((datetime1 - datetime2).total_seconds())
    return time_diff <= 86400  # 86400秒 = 1天


def render_content(menu_access: MenuAccess, **kwargs):
    # 使用新的数据获取函数：从SysState表获取任务信息，从Syscode表获取系统基本信息
    initial_data = dao_sys.get_system_monitor_data()
    
    def map_infotype_to_badge(infotype: str, taskdate: str = None, lastdatetime: str = None):
        """根据信息类型、任务日期和最后响应时间判断颜色"""
        key = (infotype or '').strip().lower()
        color = '#d9d9d9'  # 默认灰色
        
        # info 直接判绿
        if key in ('info', '信息', 'i'):
            color = '#52c41a'  # 绿
        
        # task 直接判绿
        elif key in ('task', 't'):
            color = '#52c41a'  # 绿
        
        # error 直接判红
        elif key in ('error', 'e'):
            color = '#ff4d4f'  # 红
        
        # warning 根据任务日期和最后响应时间判断
        elif key in ('warning', 'warn', 'w'):
            now_dt = datetime.now()

            def color_for_taskdate(taskdate_str: str) -> str:
                """根据任务日期字符串与当前日期判定颜色（不为空时）。
                规则：
                - 一般情况：任务日期与当前日期在一天之内判黄，否则判红。
                - 特殊格式：
                  1) yyyymm → 按 yyyymm01 处理后套用上述规则
                  2) yyyymm-yyyymmdd：
                     - 若 yyyymm 在当前月份之前 → 红
                     - 若 yyyymm 在当前月份之后 → 绿
                     - 若 yyyymm 与当前月份相同 → 解析 yyyymmdd，与当前日期一天内黄，否则红
                """
                if not taskdate_str or taskdate_str == '未设置':
                    return None

                s = taskdate_str.strip()

                # 匹配 yyyymm-yyyymmdd
                match_range = re.fullmatch(r"(\d{6})-(\d{8})", s)
                if match_range:
                    yyyymm = match_range.group(1)
                    yyyymmdd = match_range.group(2)

                    # 当前年月
                    current_yyyymm = now_dt.strftime('%Y%m')

                    if yyyymm < current_yyyymm:
                        return '#ff4d4f'  # 红（过去的月份）
                    if yyyymm > current_yyyymm:
                        return '#52c41a'  # 绿（未来的月份）

                    # 同月：解析 yyyymmdd
                    try:
                        td = datetime.strptime(yyyymmdd, '%Y%m%d')
                    except ValueError:
                        logger.warning(f"无法解析任务日期(yyyymmdd): {yyyymmdd}")
                        return '#ff4d4f'

                    return '#faad14' if is_within_one_day(td, now_dt) else '#ff4d4f'

                # 匹配纯 yyyymm
                if re.fullmatch(r"\d{6}", s):
                    try:
                        td = datetime.strptime(s + '01', '%Y%m%d')
                    except ValueError:
                        logger.warning(f"无法解析任务日期(yyyymm01): {s}")
                        return '#ff4d4f'
                    # 一般规则：
                    # - 若任务日期在当前日期之后 → 绿
                    # - 若在当前日期之前或当天：
                    #     - 过去一天内 → 黄
                    #     - 过去一天之外 → 红
                    if td.date() > now_dt.date():
                        return '#52c41a'
                    past_sec = (now_dt - td).total_seconds()
                    return '#faad14' if 0 <= past_sec <= 86400 else '#ff4d4f'

                # 常规日期解析
                td = parse_datetime_string(s)
                if td:
                    if td.date() > now_dt.date():
                        return '#faad14'  # 未来 → 黄
                    past_sec = (now_dt - td).total_seconds()
                    return '#faad14' if 0 <= past_sec <= 86400 else '#ff4d4f'
                return None

            decided = color_for_taskdate(taskdate or '')
            if decided:
                color = decided
            else:
                # 任务日期为空或不可解析时，若为 warning：按最后响应时间与现在判定
                last_response_time = parse_datetime_string(lastdatetime)
                if last_response_time and is_within_one_day(last_response_time, now_dt):
                    color = '#faad14'  # 黄
                else:
                    color = '#ff4d4f'  # 红
        
        return html.Span(style={
            'display': 'inline-block',
            'width': '16px',
            'height': '16px',
            'borderRadius': '50%',
            'backgroundColor': color,
            'boxShadow': '0 0 0 2px rgba(255, 255, 255, 0.45)'
        })
    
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
                        'infotype': map_infotype_to_badge(
                            i.get('infotype'), 
                            i.get('taskdate'), 
                            i.get('lastdatetime')
                        ),
                        'operation': [
                            {
                                'content': '详情',
                                'type': 'primary',
                                'custom': f"detail:{i['syscode']}:{i['sysname']}",
                                'danger': False,
                            },
                        ],
                    }
                    for i in initial_data
                ],
                pageSize=30,
            ),
            style={'width': '100%'},
        ),
        
        # 隐藏的详情页面跳转组件容器
        html.Div(id='detail-redirect-container', style={'display': 'none'}),
    ]


