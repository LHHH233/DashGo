
from typing import Dict, List, Set, Union, Optional, Iterator
from peewee import DoesNotExist, fn, MySQLDatabase, SqliteDatabase, IntegrityError, JOIN, Case
from common.utilities.util_logger import Log
from ..entity.table_sys import SysState,Syscode,TInfo,Tpara
from ..generator import getDateTimeGUID
import time

logger = Log.get_logger(__name__)

# 简单的内存缓存
_cache = {}
_cache_timeout = 30  # 缓存30秒

def _get_cache_key(func_name: str, *args, **kwargs) -> str:
    """生成缓存键"""
    return f"{func_name}:{hash(str(args) + str(sorted(kwargs.items())))}"

def _is_cache_valid(cache_data: dict) -> bool:
    """检查缓存是否有效"""
    return time.time() - cache_data.get('timestamp', 0) < _cache_timeout

def get_sys_state_data() -> List[Dict]:
    """获取系统状态数据，从SysState表获取任务信息，从Syscode表获取系统基本信息"""
    cache_key = _get_cache_key('get_sys_state_data')
    
    # 检查缓存
    if cache_key in _cache and _is_cache_valid(_cache[cache_key]):
        logger.info("从缓存获取系统状态数据")
        return _cache[cache_key]['data']
    
    try:
        # 新的查询逻辑：从SysState表获取任务信息，从Syscode表获取系统基本信息
        result = _get_sys_state_data_new()
        
        # 更新缓存
        _cache[cache_key] = {
            'data': result,
            'timestamp': time.time()
        }
        
        logger.info(f"成功获取 {len(result)} 条系统状态数据")
        return result
        
    except Exception as e:
        logger.error(f"获取系统状态数据失败: {e}")
        return []

def _get_sys_state_data_new() -> List[Dict]:
    """新的查询方式：从SysState表获取任务信息，从Syscode表获取系统基本信息"""
    try:
        # 查询逻辑：
        # 1. 从Syscode表获取所有有效系统的基本信息（系统编码、系统名称、主机）
        # 2. 从SysState表获取对应的任务信息（信息类型、任务日期、最后更新时间、信息内容）
        # 3. 通过系统编码关联两个表
        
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
            .where(Syscode.flag != '99')  # 排除已删除的系统
            .order_by(Syscode.flag, Syscode.syscode)
        )
        
        result = []
        for row in query:
            # 从Syscode表获取的数据
            syscode = row.syscode
            sysname = row.sysname or '未设置'
            host = row.host or '未设置'
            
            # 从SysState表获取的数据
            infotype = getattr(row, 'infotype', None)
            taskdate = getattr(row, 'taskdate', None)
            lastdatetime = getattr(row, 'lastdatetime', None)
            infotext = getattr(row, 'infotext', None)
            
            # 如果SysState表没有对应记录，尝试从TInfo表获取最新记录作为补充
            if not infotype or not taskdate or not lastdatetime:
                try:
                    latest_info = (
                        TInfo
                        .select()
                        .where(TInfo.syscode == syscode)
                        .order_by(TInfo.infotime.desc())
                        .first()
                    )
                    
                    if latest_info:
                        # 只有在SysState表数据缺失时才使用TInfo表数据
                        if not infotype:
                            infotype = latest_info.infotype
                        if not taskdate:
                            taskdate = latest_info.taskdate
                        if not lastdatetime:
                            lastdatetime = latest_info.infotime
                        if not infotext:
                            infotext = latest_info.infotext
                            
                        logger.debug(f"从TInfo表补充数据 for {syscode}: infotype={infotype}, taskdate={taskdate}")
                except Exception as e:
                    logger.warning(f"获取TInfo表补充数据失败 for syscode {syscode}: {e}")
            
            # 构建结果数据
            result.append({
                'syscode': syscode,
                'sysname': sysname,
                'host': host,
                'infotype': infotype or '未设置',
                'taskdate': taskdate or '未设置',
                'lastdatetime': lastdatetime or '未设置',
                'infotext': infotext or '暂无信息',
            })
        
        logger.info(f"成功查询到 {len(result)} 条系统状态数据")
        return result
        
    except Exception as e:
        logger.error(f"新的查询方式执行失败: {e}")
        # 如果新查询失败，回退到原来的查询方式
        logger.info("回退到原来的查询方式")
        return _fallback_get_sys_state_data()

def _fallback_get_sys_state_data() -> List[Dict]:
    """回退的查询方式，保持原有逻辑"""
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

    result = []
    for row in query:
        infotype = getattr(row, 'infotype', None)
        taskdate = getattr(row, 'taskdate', None)
        lastdatetime = getattr(row, 'lastdatetime', None)
        infotext = getattr(row, 'infotext', None)
        
        # 调试信息：打印原始数据
        # logger.debug(f"系统编码 {row.syscode}: infotype={infotype}, taskdate={taskdate}, lastdatetime={lastdatetime}, infotext={infotext}")
        
        # 如果SysState表数据为空，从TInfo表获取最新记录
        if not infotype:
            try:
                latest_info = (
                    TInfo
                    .select()
                    .where(TInfo.syscode == row.syscode)
                    .order_by(TInfo.infotime.desc())
                    .first()
                )
                
                if latest_info:
                    infotype = latest_info.infotype
                    taskdate = latest_info.taskdate
                    lastdatetime = latest_info.infotime
                    infotext = latest_info.infotext
                    logger.debug(f"从TInfo获取数据 for {row.syscode}: infotype={infotype}, taskdate={taskdate}")
            except Exception as e:
                logger.warning(f"获取TInfo数据失败 for syscode {row.syscode}: {e}")
        
        result.append({
            'syscode': row.syscode,
            'sysname': row.sysname,
            'host': row.host,
            'infotype': infotype or '未设置',
            'taskdate': taskdate or '未设置',
            'lastdatetime': lastdatetime or '未设置',
            'infotext': infotext or '暂无信息',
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


def insert_syscode(syscode: str, sysname: str, host: str, launch: str, remark: str, flag: str = "99", enabled: bool = True, schedule_type: str = "interval", interval_seconds: int = 0, cron_expr: str = "", run_at: str = "", misfire_grace_seconds: int = 300) -> bool:
    try:
        # 检查是否已存在相同的 syscode，存在则不插入，并告警
        if Syscode.select().where(Syscode.syscode == syscode).exists():
            logger.error(f"Syscode {syscode} already exists, skipping insert.")
            return False
        Syscode.create(
            id=getDateTimeGUID(),
            syscode=syscode, 
            sysname=sysname, 
            host=host, 
            launch=launch, 
            remark=remark,
            flag=flag,
            enabled=enabled,
            schedule_type=schedule_type,
            interval_seconds=interval_seconds,
            cron_expr=cron_expr,
            run_at=run_at,
            misfire_grace_seconds=misfire_grace_seconds
        )
        return True
    except IntegrityError as e:
        logger.error(f"Insert syscode failed: {e}")
        return False


def update_syscode(syscode: str, sysname: str, host: str, launch: str, remark: str, flag: str, enabled: bool = True, schedule_type: str = "interval", interval_seconds: int = 0, cron_expr: str = "", run_at: str = "", misfire_grace_seconds: int = 300, cancel_requested: bool = False) -> bool:
    """更新系统模块信息"""
    try:
        query = Syscode.update(
            sysname=sysname,
            host=host,
            launch=launch,
            remark=remark,
            flag=flag,
            enabled=enabled,
            schedule_type=schedule_type,
            interval_seconds=interval_seconds,
            cron_expr=cron_expr,
            run_at=run_at,
            misfire_grace_seconds=misfire_grace_seconds,
            cancel_requested=cancel_requested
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
                'flag': syscode_obj.flag,
                'enabled': syscode_obj.enabled,
                'schedule_type': syscode_obj.schedule_type,
                'interval_seconds': syscode_obj.interval_seconds,
                'cron_expr': syscode_obj.cron_expr,
                'run_at': syscode_obj.run_at,
                'next_run': syscode_obj.next_run,
                'misfire_grace_seconds': syscode_obj.misfire_grace_seconds,
                'cancel_requested': syscode_obj.cancel_requested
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


def clear_cache():
    """清除缓存"""
    global _cache
    _cache.clear()
    logger.info("缓存已清除")

def get_cache_info() -> Dict:
    """获取缓存信息"""
    return {
        'cache_size': len(_cache),
        'cache_keys': list(_cache.keys()),
        'cache_timeout': _cache_timeout
    }

def _derive_status_from_infotype(infotype: Optional[str]) -> str:
    """根据 infotype 字段推导运行状态标签"""
    level = (infotype or '').strip().lower()
    if not level:
        return '未知'
    if level in ('error', 'e', 'fail', 'failed'):
        return '异常'
    if level in ('warning', 'warn', 'w'):
        return '告警'
    if level in ('task', 't', 'info', 'i', 'success', 'ok'):
        return '正常'
    return infotype


def get_system_monitor_data() -> List[Dict]:
    """专门用于任务监控界面的数据获取函数
    仿照系统管理页面的简单查询方式：
    1. 从Syscode表获取所有有效系统的基本信息
    2. 逐个查询每个系统对应的SysState表数据
    3. 如果SysState表没有数据，从TInfo表获取最新记录
    """
    try:
        # 第一步：从Syscode表获取所有有效系统的基本信息
        syscode_query = (
            Syscode
            .select(Syscode.syscode, Syscode.sysname, Syscode.host, Syscode.launch)
            .where(Syscode.flag != '99')
            .order_by(Syscode.flag, Syscode.syscode)
        )
        
        result = []
        for syscode_row in syscode_query:
            syscode = syscode_row.syscode
            sysname = syscode_row.sysname or '未设置'
            host = syscode_row.host or '未设置'
            launch = syscode_row.launch or '未设置'
            
            # 第二步：查询该系统的SysState表数据
            sysstate_data = None
            try:
                sysstate_query = (
                    SysState
                    .select()
                    .where(SysState.syscode == syscode)
                    .order_by(SysState.lastdatetime.desc())  # 按最后更新时间排序，获取最新记录
                    .first()
                )
                
                if sysstate_query:
                    sysstate_data = {
                        'infotype': sysstate_query.infotype,
                        'taskdate': sysstate_query.taskdate,
                        'lastdatetime': sysstate_query.lastdatetime,
                        'infotext': sysstate_query.infotext
                    }
                    logger.debug(f"从SysState表获取到数据 for {syscode}: {sysstate_data}")
            except Exception as e:
                logger.warning(f"查询SysState表失败 for syscode {syscode}: {e}")
            
            # 第三步：如果SysState表没有数据，从TInfo表获取最新记录作为补充
            if not sysstate_data or not sysstate_data.get('infotype'):
                try:
                    latest_info = (
                        TInfo
                        .select()
                        .where(TInfo.syscode == syscode)
                        .order_by(TInfo.infotime.desc())
                        .first()
                    )
                    
                    if latest_info:
                        if not sysstate_data:
                            sysstate_data = {}
                        
                        # 只有在SysState表数据缺失时才使用TInfo表数据
                        if not sysstate_data.get('infotype'):
                            sysstate_data['infotype'] = latest_info.infotype
                        if not sysstate_data.get('taskdate'):
                            sysstate_data['taskdate'] = latest_info.taskdate
                        if not sysstate_data.get('lastdatetime'):
                            sysstate_data['lastdatetime'] = latest_info.infotime
                        if not sysstate_data.get('infotext'):
                            sysstate_data['infotext'] = latest_info.infotext
                            
                        logger.debug(f"从TInfo表补充数据 for {syscode}: infotype={sysstate_data.get('infotype')}, taskdate={sysstate_data.get('taskdate')}")
                except Exception as e:
                    logger.warning(f"获取TInfo表补充数据失败 for syscode {syscode}: {e}")
            
            # 构建结果数据
            infotype_value = sysstate_data.get('infotype') if sysstate_data else '未设置'

            result.append({
                'syscode': syscode,
                'sysname': sysname,
                'host': host,
                'launch': launch,
                'status': _derive_status_from_infotype(infotype_value),
                'infotype': infotype_value,
                'taskdate': sysstate_data.get('taskdate') if sysstate_data else '未设置',
                'lastdatetime': sysstate_data.get('lastdatetime') if sysstate_data else '未设置',
                'infotext': sysstate_data.get('infotext') if sysstate_data else '暂无信息',
            })
        
        logger.info(f"成功获取任务监控数据 {len(result)} 条")
        return result
        
    except Exception as e:
        logger.error(f"获取任务监控数据失败: {e}")
        return []


def get_unique_host_ips() -> List[str]:
    """获取唯一的主机IP列表"""
    try:
        query = (
            Syscode
            .select(Syscode.host)
            .where((Syscode.host.is_null(False)) & (Syscode.host != ''))
            .distinct()
            .order_by(Syscode.host)
        )

        hosts = []
        for row in query:
            host = (row.host or '').strip()
            if host:
                hosts.append(host)

        logger.info(f"成功获取 {len(hosts)} 个唯一主机IP")
        return hosts
    except Exception as e:
        logger.error(f"获取唯一主机IP失败: {e}")
        return []


def get_all_task_info_by_syscode(syscode: str) -> List[Dict]:
    """根据系统编码获取所有任务信息（包括TInfo表中的历史记录）"""
    try:
        # 从TInfo表获取该系统的所有任务信息
        task_infos = (
            TInfo
            .select()
            .where(TInfo.syscode == syscode)
            .order_by(TInfo.infotime.desc())
        )
        
        result = []
        for task in task_infos:
            result.append({
                'syscode': task.syscode,
                'infotype': task.infotype or '未设置',
                'infotime': task.infotime or '未设置',
                'taskdate': task.taskdate or '未设置',
                'flag': task.flag or '未设置',
                'infotext': task.infotext or '暂无信息',
            })
        
        logger.info(f"成功获取系统 {syscode} 的 {len(result)} 条任务信息")
        return result
        
    except Exception as e:
        logger.error(f"获取系统 {syscode} 的任务信息失败: {e}")
        return []


# ========== 系统参数管理相关函数 ==========

def get_para_list(host="", syspara="") -> List[Dict]:
    """获取参数列表，支持主机和参数名称过滤"""
    try:
        query = Tpara.select()
        
        if host:
            query = query.where(Tpara.host.contains(host.strip()))
        
        if syspara:
            query = query.where(Tpara.syspara.contains(syspara.strip()))
        
        query = query.order_by(Tpara.host, Tpara.syspara)
        
        result = list(query.dicts())
        logger.info(f"成功获取 {len(result)} 条参数数据")
        return result
        
    except Exception as e:
        logger.error(f"获取参数列表失败: {e}")
        return []


def insert_para(host: str, syspara: str, paravalue: str, remark: str = "") -> bool:
    """新增参数"""
    try:
        Tpara.create(
            id=getDateTimeGUID(),
            host=host.strip(),
            syspara=syspara.strip(),
            paravalue=paravalue.strip(),
            remark=(remark or '').strip()
        )
        logger.info(f"成功新增参数: {syspara}")
        return True
    except Exception as e:
        logger.error(f"新增参数失败: {e}")
        return False


def update_para(id: str, host: str, syspara: str, paravalue: str, remark: str = "") -> bool:
    """更新参数"""
    try:
        query = Tpara.update(
            host=host.strip(),
            syspara=syspara.strip(),
            paravalue=paravalue.strip(),
            remark=(remark or '').strip()
        ).where(Tpara.id == id)
        
        affected_rows = query.execute()
        if affected_rows > 0:
            logger.info(f"成功更新参数: {syspara}")
            return True
        else:
            logger.warning(f"未找到要更新的参数: {id}")
            return False
    except Exception as e:
        logger.error(f"更新参数失败: {e}")
        return False


def delete_para(id: str) -> bool:
    """删除参数"""
    try:
        query = Tpara.delete().where(Tpara.id == id)
        affected_rows = query.execute()
        if affected_rows > 0:
            logger.info(f"成功删除参数: {id}")
            return True
        else:
            logger.warning(f"未找到要删除的参数: {id}")
            return False
    except Exception as e:
        logger.error(f"删除参数失败: {e}")
        return False


def get_para_by_id(id: str) -> Optional[Dict]:
    """根据ID获取单个参数详情"""
    try:
        para_obj = Tpara.select().where(Tpara.id == id).first()
        if para_obj:
            return {
                'id': para_obj.id,
                'host': para_obj.host,
                'syspara': para_obj.syspara,
                'paravalue': para_obj.paravalue,
                'remark': para_obj.remark
            }
        return None
    except Exception as e:
        logger.error(f"获取参数详情失败: {e}")
        return None


