# -*- coding:utf-8 -*-
from odoo import _, api, fields, models
from datetime import timedelta, datetime, date
from dateutil.relativedelta import relativedelta

FREQUENCY_MULTIPLIER_v2 = {'annually': 0.0833333333333333, 'semi-annually': 0.1666666666666667, 'quarterly': 0.3333333333333333, 'bi-monthly': 0.5, 'bi-weekly': 2, 'weekly': 4.33}

class HrContract(models.Model):
    _inherit = 'hr.contract'

    schedule_pay = fields.Selection(string="Pago programado", related="structure_type_id.default_schedule_pay", tracking=True)

    # RAP
    apply_rap = fields.Boolean(string="Aplicar RAP", default=False, tracking=True)
    amount_rap = fields.Float(string='Cuota RAP', compute="_compute_rap", tracking=True)
    value_rap = fields.Float(string='Monto RAP en nómina', compute="_compute_rap", tracking=True)
    apply_in_rap = fields.Selection([('first', 'Primera quincena'),('second', 'Segunda quincena'),('both', 'Ambas quincenas')], string="Aplicar RAP en", tracking=True)
    rap_id = fields.Many2one(string="Parametros RAP", comodel_name="hr.hn.rap", tracking=True, domain=[('state','=','active')])
    # IHSS
    apply_ihss = fields.Boolean(string="Aplicar IHSS", default=False, tracking=True)
    amount_ihss = fields.Float(string='Cuota IHSS', compute="_compute_ihss", tracking=True)
    value_ihss = fields.Float(string='Monto IHSS en nómina', compute="_compute_ihss", tracking=True)
    apply_in_ihss = fields.Selection([('first', 'Primera quincena'),('second', 'Segunda quincena'),('both', 'Ambas quincenas')], string="Aplicar IHSS en", tracking=True)
    ihss_id = fields.Many2one(string="Parametros IHSS", comodel_name="hr.hn.ihss", tracking=True, domain=[('state','=','active')])
    # ISR
    apply_isr = fields.Boolean(string="Aplicar ISR", default=False, tracking=True)
    amount_isr = fields.Float(string='Cuota ISR', tracking=True)
    value_isr = fields.Float(string='Monto ISR en nómina', tracking=True)
    apply_in_isr = fields.Selection([('first', 'Primera quincena'),('second', 'Segunda quincena'),('both', 'Ambas quincenas')], string="Aplicar ISR en", tracking=True)
    isr_id = fields.Many2one(string="Parametros ISR", comodel_name="hr.hn.isr", tracking=True, domain=[('state','=','active')])
    
    benefit_deduction_ids = fields.One2many(string="Beneficios y deducciones", comodel_name="hr.hn.benefit.deduction", inverse_name="contract_id")

    montly_salary = fields.Float(string="Salario mensual", compute="_compute_montly_salary")
    salary_count = fields.Integer(string="Historial de salarios", compute="_compute_count")
    ihss_count = fields.Integer(string="Historial de IHSS", compute="_compute_count")
    rap_count = fields.Integer(string="Historial de RAP", compute="_compute_count")
    isr_count = fields.Integer(string="Historial de ISR", compute="_compute_count")
    benefit_deduction_count = fields.Integer(string="Historial de Beneficios y dedcucciones", compute="_compute_count")

    @api.depends("name")
    def _compute_count(self):
        for contract in self:
            history = self.env['hr.hn.salary.history'].search_count([('contract_id','=',contract.id),('employee_id','=',contract.employee_id.id)])
            contract.salary_count = history
            history = self.env['hr.hn.ihss.history'].search_count([('contract_id','=',contract.id),('employee_id','=',contract.employee_id.id)])
            contract.ihss_count = history
            history = self.env['hr.hn.rap.history'].search_count([('contract_id','=',contract.id),('employee_id','=',contract.employee_id.id)])
            contract.rap_count = history
            history = self.env['hr.hn.isr.history'].search_count([('contract_id','=',contract.id),('employee_id','=',contract.employee_id.id)])
            contract.isr_count = history
            history = self.env['hr.hn.benefit.deduction.history'].search_count([('contract_id','=',contract.id),('employee_id','=',contract.employee_id.id)])
            contract.benefit_deduction_count = history

    @api.depends('apply_rap','rap_id','montly_salary','apply_in_rap','schedule_pay')
    def _compute_rap(self):
        for contract in self:
            rap = 0
            rap_periodicity = 0
            if contract.apply_rap and contract.rap_id:
                if contract.montly_salary > contract.rap_id.limit_amount:
                    rap = (contract.montly_salary - contract.rap_id.limit_amount) * contract.rap_id.percentage_rap
                else:
                    rap = contract.montly_salary * contract.rap_id.percentage_rap

                if contract.apply_in_rap == 'both':
                    rap_periodicity = rap / 2
                else:
                    rap_periodicity = rap
            
            contract.amount_rap = rap
            contract.value_rap = rap_periodicity

    @api.depends('apply_ihss','ihss_id','montly_salary','apply_in_ihss','schedule_pay')
    def _compute_ihss(self):
        for contract in self:
            ihss = 0
            ihss_periodicity = 0
            if contract.apply_ihss and contract.ihss_id:
                ihss = contract.ihss_id.fee_ihss
                if contract.apply_in_ihss == 'both':
                    ihss_periodicity = ihss / 2
                else:
                    ihss_periodicity = ihss
            
            contract.amount_ihss = ihss
            contract.value_ihss = ihss_periodicity

    @api.depends('apply_isr','isr_id','montly_salary','apply_in_isr','schedule_pay','amount_rap','amount_ihss')
    def _compute_isr(self):
        for contract in self:
            isr = 0
            isr_periodicity = 0
            retention_total = 0
            months_worked = 0
            his_months_worked = 0
            total_incomes = 0
            different_months = []
            if contract.apply_isr and contract.isr_id:
                if contract.montly_salary > contract.isr_id.exempt_salary:
                    history = self.env['hr.hn.salary.history'].search([('contract_id','=',contract.id),('employee_id','=',contract.employee_id.id)], limit=1, order="create_date desc")
                    # Supongamos que 'start_date' es la fecha de inicio del contrato y 'current_date' es la fecha actual
                    start_date = contract.date_start
                    current_date = fields.Date.today()
                    # Obtener el primer día del año siguiente
                    next_year = current_date.year + 1
                    first_day_next_year = datetime(next_year, 1, 1).date()
                    # Si existe historico de salario
                    if history:
                        delta = first_day_next_year - history.end_date
                    else:
                        delta = first_day_next_year - start_date
                    months_worked = delta.days // 30  # Considerando aproximadamente 30 días por mes
                    # Si el contrato empezó en un año anterior al actual, establecer un mínimo de 12 meses
                    if months_worked > 12:
                        months_worked = 12
                    
                    total_incomes = contract.montly_salary * months_worked
                    
                    history = self.env['hr.hn.salary.history'].search([('contract_id','=',contract.id),('employee_id','=',contract.employee_id.id)], order="create_date desc")
                    if history:
                        for his in history:
                            if his.initial_date not in different_months:
                                different_months.append(his.initial_date)
                                delta = his.end_date - his.initial_date
                                his_months_worked += delta.days // 30
                                total_incomes += his.montly_salary * (delta.days // 30)

                    amount_rap = contract.amount_rap * (months_worked + his_months_worked)
                    amount_ivm = contract.ihss_id.fee_ivm * (months_worked + his_months_worked)
                    total_base = total_incomes - contract.isr_id.medical_expense - amount_rap - amount_ivm

                    for range in contract.isr_id.range_ids:
                        if range.rate > 0:
                            if total_base > range.amount_from:
                                if total_base < range.amount_to:
                                    retention_total += ((total_base - range.amount_from) * range.rate)
                                else:
                                    if range.amount_to > 0:
                                        retention_total += ((range.amount_to - range.amount_from) * range.rate)
                                    else:
                                        retention_total += ((total_base - range.amount_from) * range.rate)
            if (months_worked + his_months_worked) == 0:
                isr = (retention_total / 1)
            else:
                isr = (retention_total / (months_worked + his_months_worked))
                
            if contract.apply_in_isr == 'both':
                isr_periodicity = isr / 2
            else:
                isr_periodicity = isr

            contract.amount_isr = isr
            contract.value_isr = isr_periodicity

    @api.depends('schedule_pay','wage')
    def _compute_montly_salary(self):
        for contract in self:
            montly_salary = contract.wage * FREQUENCY_MULTIPLIER_v2.get(contract.schedule_pay, 1)
            contract.montly_salary = montly_salary
            
    def write(self, vals):
        for contract in self:
            # Valores anteriores
            previous_department = None
            previous_job = None
            previous_wage = contract.wage
            previous_montly_salary = contract.montly_salary
            previous_schedule_pay = contract.schedule_pay
            if contract.department_id:
                if contract.department_id.record_salary_history:
                    previous_department = contract.department_id.id
                    
                    if contract.job_id:
                        previous_job = contract.job_id.id

                    # Valores estaticos
                    contract_id = contract.id
                    employee_id = contract.employee_id.id
                    # Evaluo si se cambio el salario
                    if vals.get('wage'):
                        # Busco si el contrato ya tiene historial de salarios
                        history = self.env['hr.hn.salary.history'].search([('contract_id','=',contract_id),('employee_id','=',employee_id)], limit=1, order="create_date desc")
                        # Si existe tomo la fecha de fin del ultimo historial como fecha de inicio para el nuevo registro
                        if history:
                            initial_date = history.end_date
                        # Si no existe tomo la fecha de inicio del contrato como fecha de inicio para el nuevo registro
                        else:
                            initial_date = contract.date_start
                        # Llamo la funcion y mando los parametros
                        self.register_salary_history(contract_id, employee_id, previous_department, previous_job, previous_wage, previous_schedule_pay, previous_montly_salary, initial_date)

        return super(HrContract, self).write(vals)

    def register_salary_history(self, contract, employee, previous_department, previous_job, previous_wage, previous_schedule_pay, previous_montly_salary, initial_date):
        history = self.env['hr.hn.salary.history']
        today = datetime.now() - timedelta(hours=6)
        vals = {
            'contract_id': contract,
            'employee_id': employee,
            'department_id': previous_department,
            'job_id': previous_job,
            'salary': previous_wage,
            'schedule_pay': previous_schedule_pay,
            'montly_salary': previous_montly_salary,
            'initial_date': initial_date,
            'end_date': today.date()
        }
        history.create(vals)