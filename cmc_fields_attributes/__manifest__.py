# -*- coding: utf-8 -*-
{
    'name': "Atributos de campos",

    'summary': """
        Atributos de multiples campos de la ficha del empleado a medida para la empresa""",

    'description': """
        Este módulo añade un atributos en especifico a multiples campos del empleado
    """,

    'author': "Soluciones CMC",
    'website': "www.solucionescmc.net",
    'license': 'LGPL-3',
    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '1.0',

    # any module necessary for this one to work correctly
    'depends': ['hr'],

    # always loaded
    'data': [
        'views/hr_employee_views.xml',
    ],
    # only loaded in demonstration mode
}
