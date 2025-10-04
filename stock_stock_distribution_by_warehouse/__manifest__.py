# -*- coding: utf-8 -*-
{
    'name': "Distribución de Stock por Ubicación",
    'summary': "Distribución de Stock por Ubicación",
    'description': """
    
    Distribución de Stock por Ubicación hasta el segundo nivel

    """,
    'author': "Jhonny Martínez Espinoza",
    'website': "http://sysneo.pe",
    'category': '',
    'version': '0.2',
    'depends': ['stock_stock_by_warehouse'],
    'data': [
        'views/stock_picking_view.xml',
    ],
    'installable': True,
    'assets': {
        'web.assets_backend': [
            'stock_stock_distribution_by_warehouse/static/src/js/stock_distribution_widget.js',
        ],
        'web.assets_qweb': [
            'stock_stock_distribution_by_warehouse/static/src/xml/**/*',
        ],
    },
}