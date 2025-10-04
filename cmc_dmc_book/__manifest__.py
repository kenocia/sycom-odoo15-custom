# -*- coding: utf-8 -*-
{
    'name': "CMC DMC BOOK",

    'summary': """
        Declaración Mensual de Compras, reporte Alcaldía de Honduras""",

    'description': """
        Este módulo añade un nuevo menu en el apartado de contabilidad-informes
    """,

    'author': "Soluciones CMC - Carlos Eduardo Salinas",
    'website': "www.solucionescmc.net",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'cmc_sar_taxes', 'cmc_purchase_book', 'campos_dmc', 'secuencia_boleta_de_compra', 'l10n_hn_edi',
                'l10n_latam_invoice_document', 'report_xlsx'],

    # always loaded
    'data': [
        'security/groups.xml',
        'security/ir.model.access.csv',
        'views/dmc_book_lines.xml',
        'views/dmc_book.xml',
        'views/account_journal.xml',
        'views/menus.xml',
        'reports/action_reports.xml',
    ],
    # only loaded in demonstration mode
}
