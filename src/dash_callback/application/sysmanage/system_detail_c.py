from server import app
from dash.dependencies import Input, Output, State
import dash
from database.sql_db.dao import dao_sys


# 分页变化时，按页拉取 TInfo（服务端分页）
@app.callback(
    Output('system-detail-table', 'data'),
    [
        Input('system-detail-pagination', 'current'),
        Input('system-detail-pagination', 'pageSize'),
    ],
    State('system-detail-syscode-store', 'data'),
    prevent_initial_call=True,
)
def load_page_data(current: int, pageSize: int, syscode: str):
    if not syscode:
        raise dash.exceptions.PreventUpdate

    # 转换为后端分页参数
    current = current or 1
    pageSize = pageSize or 20
    pageno = max(current - 1, 0)

    total_count, page_data = dao_sys.get_sys_info_data(syscode=syscode, pageno=pageno, rows=pageSize)

    return [
        {
            'key': f"{i['infotime']}_{i['infotype']}_{idx}",
            'infotime': i['infotime'],
            'infotype': i['infotype'],
            'infotext': i['infotext'],
        }
        for idx, i in enumerate(page_data)
    ]


