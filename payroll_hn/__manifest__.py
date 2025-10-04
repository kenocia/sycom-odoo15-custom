# -*- coding: utf-8 -*-
{
    'name': "Nómina Honduras",
    "author": "Christopher Gonzalez / CESL",
    'summary': '', 
    'description': """
        Nómina Honduras
    """,          
    'version': '2.3',
    'license': 'LGPL-3',
    'depends': ['hr', 'hr_contract', 'hr_payroll', 'hr_payroll_account', 'cmc_sales_book'],
    'category': 'Human Resources/Payroll',
    "data": [
        "security/ir.model.access.csv",
        "data/hr_payroll_structure.xml",
        "data/hr_salary_rule.xml",
        "views/hr_hn_ihss_views.xml",
        "views/hr_hn_rap_views.xml",
        "views/hr_hn_isr_views.xml",
        "views/hr_salary_rule_views.xml",
        "views/hr_salary_rule_category_views.xml",
        "views/hr_hn_salary_history_views.xml",
        "views/hr_hn_ihss_history_views.xml",
        "views/hr_hn_rap_history_views.xml",
        "views/hr_hn_isr_history_views.xml",
        "views/hr_hn_benefit_deduction_history_views.xml",
        "views/hr_contract_views.xml",
        "views/hr_department_views.xml",
        "views/hr_payslip_views.xml",
        "views/hr_payslip_run_views.xml",
        "reports/report_payslip.xml",
        "reports/isr_report.xml",
        "reports/payment_voucher.xml",
        "wizard/hr_hn_assign_benefit_deduction_views.xml",
        "wizard/hr_hn_pause_benefit_deduction_views.xml",
        "wizard/hr_hn_delete_benefit_deduction_views.xml",
        "views/menuitem.xml",
    ],
    'assets': {
        'web.assets_qweb': [
            'payroll_hn/static/src/components/*/*.xml',
        ],
        'web.assets_backend': [
            'payroll_hn/static/src/components/*/*.js',
            'payroll_hn/static/src/components/*/*.css',
        ]
    },
    'installable': True,
    'application': False,
}