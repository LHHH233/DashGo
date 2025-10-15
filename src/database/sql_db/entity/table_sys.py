from peewee import CharField, Model, TextField, BooleanField, IntegerField
from ..conn import db


class BaseModel(Model):
    class Meta:
        database = db()

class SysState(BaseModel):
    id = CharField(primary_key=True, max_length=60, help_text='主键ID')
    syscode= CharField(max_length=50, help_text='系统编码')
    infotype = CharField(max_length=50, help_text='信息类型')
    taskdate = CharField(max_length=20, help_text='任务日期')
    lastdatetime = CharField(max_length=20, help_text='最后更新时间')
    infotext= TextField(null=True,help_text='信息内容')

    class Meta:
        table_name = 't_state'

class Syscode(BaseModel):
    id = CharField(primary_key=True, max_length=60, help_text='主键ID')
    syscode = CharField(max_length=50, default='', help_text='系统代码')
    sysname = CharField(max_length=200, default='', help_text='系统名称')
    flag = CharField(max_length=10, default='', help_text='标记')
    launch = CharField(max_length=500, default='', help_text='启动信息')
    days = CharField(max_length=5, default='', help_text='天数')
    host = CharField(max_length=50, default='', help_text='主机')
    remark = TextField(null=True, help_text='备注')
    enabled = BooleanField(default=True, help_text='是否启用')
    schedule_type = CharField(max_length=20, default='interval', help_text='调度类型')
    interval_seconds = IntegerField(default=0, help_text='间隔秒数')
    cron_expr = CharField(max_length=100, default='', help_text='Cron表达式')
    run_at = CharField(max_length=100, default='', help_text='运行时间')
    next_run = CharField(max_length=100, default='', help_text='下次运行时间')
    misfire_grace_seconds = IntegerField(default=300, help_text='错失容忍秒数')
    cancel_requested = BooleanField(default=False, help_text='是否请求取消')

    class Meta:
        table_name = 't_syscode'
    

class TInfo(BaseModel):
    id = CharField(primary_key=True, max_length=60, help_text='主键ID')
    syscode = CharField(max_length=50, default='', help_text='系统编码')
    infotime = CharField(max_length=50, default='', help_text='信息时间')
    infotype = CharField(max_length=20, default='', help_text='信息类型')
    infotext = TextField(default='', help_text='信息内容')
    taskdate = CharField(max_length=50, default='', help_text='任务日期')
    flag = CharField(max_length=50, default='', help_text='任务标志')

    class Meta:
        table_name = 't_info'

"""
CREATE TABLE `T_Para` (
  `ID` varchar(60) NOT NULL DEFAULT '',
  `Host` varchar(50) DEFAULT '' COMMENT '主机ip地址',
  `SysPara` varchar(500) DEFAULT '' COMMENT '参数名',
  `ParaValue` varchar(500) DEFAULT '' COMMENT '参数值',
  `Remark` text COMMENT '备注',
  PRIMARY KEY (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""

class Tpara(BaseModel):
    id = CharField(primary_key=True, max_length=60, help_text='主键ID')
    host = CharField(max_length=50, default='', help_text='主机ip地址')
    syspara = CharField(max_length=500, default='', help_text='参数名')
    paravalue = CharField(max_length=500, default='', help_text='参数值')
    remark = TextField(null=True, help_text='备注')

    class Meta:
        table_name = 't_para'