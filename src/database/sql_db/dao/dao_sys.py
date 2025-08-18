
from typing import Dict, List, Set, Union, Optional, Iterator
from peewee import DoesNotExist, fn, MySQLDatabase, SqliteDatabase, IntegrityError, JOIN, Case
from common.utilities.util_logger import Log
from ..entity.table_sys import SysState,Syscode,TInfo,Tpara
from ..generator import getDateTimeGUID

logger = Log.get_logger(__name__)

def get_sys_state_data() -> List[Dict]:
    query = (
        Syscode
        .select(
            Syscode.syscode,
            Syscode.sysname,
            Syscode.host,
            SysState.infotype,
            SysState.taskdate,
            SysState.lastdatetime.alias("lastdatetime"),
            SysState.infotext
        )
        .join(SysState, JOIN.LEFT_OUTER, on=(Syscode.syscode == SysState.syscode))
        .where(Syscode.flag != '99')
        .order_by(Syscode.flag, Syscode.syscode)
    )

    # 转换为字典列表
    result = []
    for row in query:
        # 直接使用选择列绑定到主模型实例上的属性，避免访问 row.sysstate
        result.append({
            'syscode': row.syscode,
            'sysname': row.sysname,
            'host': row.host,
            'infotype': getattr(row, 'infotype', None),
            'taskdate': getattr(row, 'taskdate', None),
            'lastdatetime': getattr(row, 'lastdatetime', None),
            'infotext': getattr(row, 'infotext', None),
        })
    return result


def get_sys_info_data(syscode: str, pageno: int = 0, rows: int = 100) -> tuple:
    offset = pageno * rows
    
    # 分页查询
    query = (
        TInfo
        .select()
        .where(TInfo.syscode == syscode)
        .order_by(TInfo.infotime.desc())
        .limit(rows)
        .offset(offset)
    )
    # 转换为字典列表
    info_list = list(query.dicts())

    # 获取总记录数
    total_count = (
        TInfo
        .select(fn.COUNT(TInfo.id))
        .where(TInfo.syscode == syscode)
    ).scalar()  # 使用 scalar() 获取结果
    
    return total_count, info_list


def get_function_list(syscode="", sysname="") -> List[Dict]:

    query = Syscode.select()

    if syscode:
        query = query.where(Syscode.syscode == syscode.strip())

    if sysname:
        query = query.where(Syscode.sysname.contains(sysname.strip()))

    query = query.order_by(Syscode.flag, Syscode.syscode)

    return list(query.dicts())


def insert_syscode(syscode: str, sysname: str, host: str, launch:str,remark:str) -> bool:
    try:
        # 检查是否已存在相同的 syscode，存在则不插入，并告警
        if Syscode.select().where(Syscode.syscode == syscode).exists():
            logger.error(f"Syscode {syscode} already exists, skipping insert.")
            return False
        Syscode.create(id=getDateTimeGUID(),syscode=syscode, sysname=sysname, host=host, launch=launch, remark=remark,flag="99")
        return True
    except IntegrityError as e:
        logger.error(f"Insert syscode failed: {e}")
        return False


def update_syscode(syscode: str, sysname: str, host: str, launch: str, remark: str) -> bool:
    """更新系统模块信息"""
    try:
        query = Syscode.update(
            sysname=sysname,
            host=host,
            launch=launch,
            remark=remark
        ).where(Syscode.syscode == syscode)
        
        affected_rows = query.execute()
        return affected_rows > 0
    except Exception as e:
        logger.error(f"Update syscode failed: {e}")
        return False


def delete_syscode(syscode: str) -> bool:
    """删除系统模块"""
    try:
        query = Syscode.delete().where(Syscode.syscode == syscode)
        affected_rows = query.execute()
        return affected_rows > 0
    except Exception as e:
        logger.error(f"Delete syscode failed: {e}")
        return False


def get_syscode_by_code(syscode: str) -> Optional[Dict]:
    """根据系统编码获取模块信息"""
    try:
        syscode_obj = Syscode.select().where(Syscode.syscode == syscode).first()
        if syscode_obj:
            return {
                'id': syscode_obj.id,
                'syscode': syscode_obj.syscode,
                'sysname': syscode_obj.sysname,
                'host': syscode_obj.host,
                'launch': syscode_obj.launch,
                'remark': syscode_obj.remark,
                'flag': syscode_obj.flag
            }
        return None
    except Exception as e:
        logger.error(f"Get syscode failed: {e}")
        return None


def update_task_info(syscode: str, infotype: str, taskdate: str, infotext: str) -> bool:
    """更新任务信息"""
    try:
        query = SysState.update(
            infotype=infotype,
            taskdate=taskdate,
            infotext=infotext
        ).where(SysState.syscode == syscode)
        
        affected_rows = query.execute()
        return affected_rows > 0
    except Exception as e:
        logger.error(f"Update task info failed: {e}")
        return False


def get_task_info_by_syscode(syscode: str) -> Optional[Dict]:
    """根据系统编码获取任务信息"""
    try:
        task_obj = SysState.select().where(SysState.syscode == syscode).first()
        if task_obj:
            return {
                'id': task_obj.id,
                'syscode': task_obj.syscode,
                'infotype': task_obj.infotype,
                'taskdate': task_obj.taskdate,
                'lastdatetime': task_obj.lastdatetime,
                'infotext': task_obj.infotext
            }
        return None
    except Exception as e:
        logger.error(f"Get task info failed: {e}")
        return None


def delete_task_info(syscode: str) -> bool:
    """删除任务信息"""
    try:
        query = SysState.delete().where(SysState.syscode == syscode)
        affected_rows = query.execute()
        return affected_rows > 0
    except Exception as e:
        logger.error(f"Delete task info failed: {e}")
        return False


