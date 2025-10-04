# -*- coding: utf-8 -*-
{
    'name': "CMC SAR PURCHASE BOOK",

    'summary': """
        This module add SAR Purchase Book to th accounting module""",

    'description': """
        The module provides an excel report and a PDF report.    """,

    'author': "CMC - Carlos Eduardo Salinas / Christopher Gonzales",
    'website': "https://www.linkedin.com/in/carlos-eduardo-salinas-lara/",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '15.1.0',

    # any module necessary for this one to work correctly
    'depends': ['base', 'account', 'account_accountant', 'cmc_sar_taxes', 'report_xlsx', 'secuencia_boleta_de_compra'],

    # always loaded
    'data': [
        'security/groups.xml',
        'security/ir.model.access.csv',
        'data/sar_paper_formats.xml',
        'views/account_move.xml',
        'views/sar_purchase_book.xml',
        'views/account_journal.xml',
        'views/res_partner.xml',
        'views/menus.xml',
        'reports/sar_purchase_book.xml',
        'reports/action_reports.xml',

    ],
}
