# 搜索功能
@app.callback(
    Output('syscode-table', 'data', allow_duplicate=True),
    Input('search-button', 'nClicks'),
    [
        State('syscode-input', 'value'),
        State('sysname-input', 'value'),
    ],
    prevent_initial_call=True,
)
def search_sys(nClicks, search_syscode, search_sysname):
    """搜索模块"""
    data = dao_sys.get_function_list(
        syscode=search_syscode or '',
        sysname=search_sysname or ''
    )
    return [
        {
            'key': i['syscode'],
            **i,
            'operation': [
                {
                    'content': t__default('编辑'),
                    'type': 'primary',
                    'custom': 'update:' + i['syscode'],
                },
                {
                    'content': t__default('删除'),
                    'type': 'primary',
                    'custom': 'delete:' + i['syscode'],
                    'danger': True,
                },
            ],
        }
        for i in data
    ]
