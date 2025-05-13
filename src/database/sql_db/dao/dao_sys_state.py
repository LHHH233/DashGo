from database.sql_db.conn import db
from typing import Dict, List, Set, Union, Optional, Iterator
from itertools import chain, repeat
from dataclasses import dataclass
from datetime import datetime
from common.utilities import util_menu_access
import json
import hashlib
from peewee import DoesNotExist, fn, MySQLDatabase, SqliteDatabase, IntegrityError, JOIN, Case
from peewee import PostgresqlDatabase
from common.utilities.util_logger import Log
from common.utilities.util_menu_access import get_menu_access
from ..entity.table_t_state import SysState,Syscode,TInfo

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


