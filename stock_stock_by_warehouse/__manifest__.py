# -*- coding: utf-8 -*-
{
    'name': "Stock por Ubicación en Transferencias",
    'summary': "Stock por Ubicación en Transferencias",
    'description': """
    
    Stock por Ubicación en las lineas de Transferencias.

    """,
    'author': "Jhonny Martínez Espinoza",
    'website': "http://sysneo.pe",
    'category': '',
    'version': '0.2',
    'depends': ['sale_stock_by_warehouse'],
    'data': [
        'views/stock_picking_view.xml',
    ],
    'installable': True,
    # 'assets': {
    #     'web.assets_backend': [
    #         'sale_stock_by_warehouse/static/src/js/sale_line_stock_widget.js',
    #     ],
    #     'web.assets_qweb': [
    #         'sale_stock_by_warehouse/static/src/xml/**/*',
    #     ],
    # },
}