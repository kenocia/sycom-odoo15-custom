# -*- coding: utf-8 -*-
{
    'name': "Bank",

    'summary': """
        Record of bank movements, of your company, debits, credits, transfers, deposits, checks.""",

    'description': """
        Record of bank movements, of your company, debits, credits, transfers, deposits, checks.
    """,

    'author': "Gloobal Smarth",
    'website': "http://www.gloobalsmarth.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/14.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'account',
    'version': '1.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account_accountant','analytic','report_xlsx'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/account_journal_inh.xml',
        'views/account_move_inh.xml',
        'views/bank_view.xml',
        'views/account_payment_inh.xml',
        'wizard/wizard_report_bank_movements.xml',
        'views/menu_item.xml',
        'report/check_format.xml',
        'report/report_actions.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
    ],
    'license':'OPL-1',
}
