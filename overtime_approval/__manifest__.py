# -*- coding: utf-8 -*-
{
    'name': "Aprobacion de horas extra",
    'version': '1.0',
    'category': 'Human Resources/Payroll',
    'summary': 'Desarrollo exclusivo para Sycom',
    'description': """
        Extra - APROBACION DE HORAS EXTRA
    """,
    'sequence': 101,
    "author": '',
    'support': '',
    'website': '',
    'depends': ['payroll_hn'],
    'demo': [],
    "data": [
        "security/ir.model.access.csv",
        "security/groups.xml",
        "data/hr_salary_rule.xml",
        "views/overtime_approval_work_schedule_views.xml",
        "views/hr_contract_inherit_views.xml",
        "views/overtime_hours_views.xml",
        "views/config_overtime_hours_views.xml",
        "views/menus.xml",
    ],
    'qweb': [],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'OPL-1',
    'images': ['static/description/icon.png'],
} 