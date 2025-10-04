# -*- coding: utf-8 -*-

{
    'name': "Barcode Custom",
    'summary': "Use barcode scanners to process logistics operations",
    'description': """
This module enables the barcode scanning feature for the warehouse management system.
    """,
    'category': 'Inventory/Inventory',
    'sequence': 255,
    'version': '1.0',
    'depends': [
                'web',
                'stock',
                'stock_barcode', ],
    'data': [
        'views/stock.xml',
    ],
    'installable': True,
    'author': 'SysNeo Consulting S.A.C',
    'website': 'https://sysneo.pe/',
    'assets': {
        'web.assets_backend': [
            'stock_barcode_custom/static/src/**/*.js',
        ],
        'web.assets_qweb': [
            'stock_barcode_custom/static/src/**/*.xml',
        ],
    }
}
