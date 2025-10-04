# -*- coding: utf-8 -*-
{
    'name': "CMC SAR TAXES",

    'summary': """
        This module add SAR Taxes calculation to the invoices""",

    'description': """
        This module add SAR Taxes calculation to the invoices    """,

    'author': "CMC - Carlos Eduardo Salinas / Christopher Gonzales",
    'website': "https://www.linkedin.com/in/carlos-eduardo-salinas-lara/",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '15.1.0',

    # any module necessary for this one to work correctly
    'depends': ['base', 'account', 'account_accountant'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/account_tax.xml',
        'views/account_move.xml'
    ],
}
