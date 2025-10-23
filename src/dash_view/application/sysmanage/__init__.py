# 系统管理模块
from . import sys_mag
from . import system_detail
from . import para_mgmt

# 一级菜单的标题、图标和显示顺序
title = '系统管理'
icon = 'antd-setting'
order = 9999

__all__ = ['sys_mag', 'system_detail', 'para_mgmt']