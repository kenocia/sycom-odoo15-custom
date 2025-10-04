# -*- coding: utf-8 -*-
{
    'name': "Autogestión RRHH",
    'summary': 'Autogestión RRHH', 
    'description': """
        Autogestión RRHH
    """,          
    'version': '1.0',
    'license': 'LGPL-3',
    'depends': ['hr', 'hr_contract', 'hr_holidays'],
    'category': 'Human Resources/Payroll',
    "data": [
        "security/ir.model.access.csv",
        "security/groups.xml",
        "data/hr_leave_type.xml",
        "views/hr_self_management_views.xml",
        "views/hr_leave_type_views.xml",
        "views/hr_employee_views.xml",
        "wizard/leave_register_views.xml",
        "wizard/vacations_consult_views.xml",
        "views/menus.xml",
        
    ],
    'installable': True,
    'application': True,
}