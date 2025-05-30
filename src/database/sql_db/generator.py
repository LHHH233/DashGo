import uuid
import datetime

def getDateTimeGUID() -> str:
    """
    获取带时间标识的全局唯一值.
    The format is YYYYMMDD-HHMMSS-UUID.
    """
    now = datetime.datetime.now()
    date_str = now.strftime("%Y%m%d%H%M%S-%f")
    unique_id = str(uuid.uuid4())
    return f"{date_str}-{unique_id}"