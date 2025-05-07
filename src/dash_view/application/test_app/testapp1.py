from common.utilities.util_menu_access import MenuAccess
import feffery_antd_components as fac
import feffery_utils_components as fuc
from common.utilities.util_logger import Log
from dash_components import Card
from database.sql_db.dao import dao_sys_state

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
    return fac.AntdTable(
        columns=[
            {'title': '系统编码', 'dataIndex': 'syscode', 'width': '10%'},
            {'title': '系统名称', 'dataIndex': 'sysname', 'width': '20%'},
            {'title': '信息类型', 'dataIndex': 'infotype', 'width': '10%'},
            {'title': '任务日期', 'dataIndex': 'taskdate', 'width': '20%'},
            {'title': '最后响应时间', 'dataIndex': 'lastdatetime', 'width': '20%'},
            {'title': '信息内容', 'dataIndex': 'infotext', 'width': '20%'},
        ],
        data=data,
        bordered=True
    )
        
    

