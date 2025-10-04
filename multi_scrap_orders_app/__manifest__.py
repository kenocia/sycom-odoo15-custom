# -*- coding: utf-8 -*-
{
    "name" : "Odoo Scrap Order for Multi Products Apps",
    "author": "Edge Technologies",
    "version" : "15.0.1.0",
    "live_test_url":'https://youtu.be/dp3q8HSb-LE',
    "images":["static/description/main_screenshot.png"],
    'summary': 'Multiple Products Scrap Order for Multi Product Scrap Orders for Multiple Product Scrap Order Create Scrap Order for Multiple Product Scrap Order Mass Product Scrap Order Create Scrap for Multi Product Create Scrap Order for Mass Product Scrap Orders',
    "description": """
        This App helps User to Scrap Multi Product At Ones.
    """,
    "license" : "OPL-1",
    "depends" : ['base','sale_management','stock'],
    "data": [
        'security/scrap_group.xml',
        'security/ir.model.access.csv',
        'data/stock_data.xml',
        'wizard/scrap_product_produce_views.xml',
        'views/scrap_order_view.xml',
        'views/stock_picking_view.xml',
    ],
    "auto_install": False,
    "installable": True,
    "price": 15,
    "currency": 'EUR',
    "category" : "Warehouse",
    
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

