import feffery_antd_components as fac
from i18n import translator


class Table(fac.AntdTable):
    def __init__(self, *args, **kwargs):
        kwargs['bordered'] = True
        kwargs['locale'] = translator.get_current_locale()
        if kwargs.get('style', None) is not None:
            kwargs['style'] = {**kwargs['style'], 'width': '100%'}
        else:
            kwargs['style'] = {'width': '100%'}
        kwargs['size'] = 'small'

        # 明确的分页设置；仅在缺失时提供合理的默认值
        if 'pagination' not in kwargs:
            kwargs['pagination'] = {
                'pageSize': 10 if kwargs.get('pageSize', None) is None else kwargs['pageSize'],
                'showSizeChanger': True,
                'pageSizeOptions': [10, 20, 30, 40, 50, 100],
                'showQuickJumper': True,
                'position': 'bottomLeft',
            }

        # 确保 pageSize 不直接传递；它是分页配置的一部分
        if kwargs.get('pageSize', None) is not None:
            kwargs.pop('pageSize')
        super().__init__(*args, **kwargs)
