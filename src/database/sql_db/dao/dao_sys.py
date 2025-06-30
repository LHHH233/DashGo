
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
        result.append({
            'syscode': row.syscode,
            'sysname': row.sysname,
            'host': row.host,
            'infotype': row.sysstate.infotype if row.sysstate else None,
            'taskdate': row.sysstate.taskdate if row.sysstate else None,
            'lastdatetime': row.sysstate.lastdatetime if row.sysstate else None,
            'infotext': row.sysstate.infotext if row.sysstate else None,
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


