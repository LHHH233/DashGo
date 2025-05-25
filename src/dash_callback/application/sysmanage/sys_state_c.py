from server import app
from dash.dependencies import Input, Output, State
import feffery_antd_components as fac
import feffery_utils_components as fuc
from uuid import uuid4
from dash import ctx
from database.sql_db.dao import dao_sys_state



@app.callback(
    Output('drawer_basic_demo', 'visible'),
    Output('syscode-store', 'data'),  # 保存当前 syscode
    [
        Input('table-click-event-demo', 'nClicksCell'),
        Input('table-click-event-demo', 'nDoubleClicksCell'),
    ],
    [
        State('table-click-event-demo', 'recentlyCellClickRecord'),
        State('table-click-event-demo', 'recentlyCellDoubleClickRecord'),

    ],
    prevent_initial_call=True,
)
def show_drawer(nc, ndc, click_record, double_click_record):
    triggered = ctx.triggered_id
    record = double_click_record if triggered == 'table-click-event-demo' and ndc else click_record

    if record:
        syscode = record.get("syscode")
        return True, syscode
    return False, ""


@app.callback(
    Output('res-table', 'data'),
    Output('res-table', 'pagination'),
    [
        Input('res-table', 'pagination'),
        Input('syscode-store', 'data')  # 当前系统编码
    ],
    prevent_initial_call=True,
)
def update_table_data(pagination, syscode):
    if not syscode:
        return [], {'total': 0, 'current': 1, 'pageSize': 45}

    current = pagination.get("current", 1)
    page_size = pagination.get("pageSize", 45)
    pageno = current - 1

    total, info_list = dao_sys_state.get_sys_info_data(syscode, pageno=pageno, rows=page_size)
    print(f"当前页码: {current}, 每页大小: {page_size}, 总记录数: {total}")

    return info_list, {
        'total': total,
        'current': current,
        'pageSize': page_size,
        'showSizeChanger': True,
        'pageSizeOptions': [10, 20, 30],
        'position': 'bottomCenter',
        'showQuickJumper': True,
    }

# 加载状态控制回调
@app.callback(
    Output('res-table-loading', 'spinning'),
    Output('res-table-loading', 'tip'),
    Input('res-table', 'data'),
    State('loading-text-store', 'data'),
    prevent_initial_call=True
)
def update_loading_status(table_data, loading_text):
    if table_data is None or len(table_data) == 0:
        return True, loading_text or "正在加载数据..."
    return False, None
