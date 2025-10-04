from odoo import api, fields, models, tools, _
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta
from datetime import datetime
from odoo.osv import expression

class HrHnIsr(models.Model):
    _name = 'hr.hn.isr'
    _description = 'ISR HN'
    _inherit = ['mail.thread']

    name = fields.Char(string="Nombre", required=True, tracking=True, copy=False)
    currency_id = fields.Many2one(string='Currency', comodel_name='res.currency', default=lambda self:self.env.user.company_id.currency_id.id, required=True)
    state = fields.Selection(string="Estado", selection=[('draft', 'Inactivo'),('active','Activo'),], default='draft', tracking=True)
    exempt_salary = fields.Float(string="Salario Exento")
    medical_expense = fields.Float(string="Gastos Médicos")
    range_ids = fields.One2many(string="Rangos", comodel_name="hr.hn.isr.ranges", inverse_name="isr_id")
    contract_count = fields.Integer(string="Contratos", compute="_compute_count")
    isr_line_ids = fields.One2many("hn.isr.line", "parent_id", "Detail")


    @api.depends("name")
    def _compute_count(self):
        for isr in self:
            contracts = self.env['hr.contract'].search_count([('isr_id','=',isr.id)])
            isr.contract_count = contracts

    _sql_constraints = [('name_unique', 'unique(name)', '¡El nombre debe ser único!'),]

    """ Verifica y valida que solo pueda existir un registro activo a la vez. """
    @api.constrains('state')
    def _check_unique_active_state(self):
        for record in self:
            active_records = self.search_count([('state', '=', 'active'), ('id', '!=', record.id)])
            if record.state == 'active' and active_records > 0:
                raise ValidationError("¡Ya existe un registro activo!")


    def delete_lines(self):
        """
            This method clean all the lines of the report.
        """
        for r in self:
            for line in r.isr_line_ids:
                line.unlink()
            r.action_draft()
    
    def set_isr_amount_on_contracts(self):
        """
            This method will take the isr fee computed field in the table lines and set that amount in the employee's contracts.
        """
        
        for r in self: 
            for line in r.isr_line_ids:
                line.contract_id.amount_isr = line.isr_fee
                
                if line.contract_id.apply_in_isr == 'both':
                    line.contract_id.value_isr = line.isr_fee / 2
                else:
                    line.contract_id.value_isr = line.isr_fee

    """ Establece el estado como borrador. """
    def action_draft(self):
        self.write({'state': 'draft'})
    
    """ Establece el estado como activo. """
    def action_active(self):
        self.set_isr_amount_on_contracts()
        self.write({'state': 'active'})

    def get_branches(self):
        """
            This function return an array with all branches present on the lines of the report
        """
        for r in self:
            branches = set(r.isr_line_ids.mapped('branch_name'))

            return branches

    def compute_isr_totals_by_branch(self, branch_name):
        for r in self:
            lines = r.isr_line_ids.search([('branch_name', '=', branch_name)])

            other_income = sum(lines.mapped('other_income'))
            rap = sum(lines.mapped('amount_rap'))
            ivm = sum(lines.mapped('amount_ivm'))
            amount_membership = sum(lines.mapped('amount_membership'))
            other_expenses = sum(lines.mapped('other_expenses'))
            total_base = sum(lines.mapped('total_base'))
            total_tax = sum(lines.mapped('total_tax'))
            isr_fee = sum(lines.mapped('isr_fee'))

            json_subtotal = {
                'other_income': other_income,
                'rap': rap,
                'ivm': ivm,
                'amount_membership': amount_membership,
                'other_expenses': other_expenses,
                'total_base': total_base,
                'total_tax': total_tax,
                'isr_fee': isr_fee
            }

            #print(json_subtotal)

            return json_subtotal

    def get_isr_table(self):
        for r in self:
            contracts = self.env['hr.contract'].search([('isr_id', '=', r.id)])
            print(len(contracts))
            for contract in contracts:
                total_incomes = 0
                isr = 0
                isr_periodicity = 0
                retention_total = 0
                months_worked = 0
                his_months_worked = 0
                total_incomes = 0
                different_months = []
                amount_rap = 0
                amount_ivm = 0
                total_base = 0

                history = self.env['hr.hn.salary.history'].search(
                    [('contract_id', '=', contract.id), ('employee_id', '=', contract.employee_id.id)], limit=1,
                    order="create_date desc")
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

                history = self.env['hr.hn.salary.history'].search(
                    [('contract_id', '=', contract.id), ('employee_id', '=', contract.employee_id.id)],
                    order="create_date desc")
                if history:
                    for his in history:
                        if his.initial_date not in different_months:
                            different_months.append(his.initial_date)
                            delta = his.end_date - his.initial_date
                            his_months_worked += delta.days // 30
                            total_incomes += his.montly_salary * (delta.days // 30)

                amount_rap = contract.amount_rap * (months_worked + his_months_worked)
                amount_ivm = contract.ihss_id.fee_ivm * (months_worked + his_months_worked)



                #Creamos las lineas del reporte
                r.isr_line_ids = [(0, 0, {
                    'wage': contract.montly_salary,
                    'employee_id': contract.employee_id.id,
                    'contract_id': contract.id,
                    'branch_name': contract.employee_id.branch_id.name or 'Undefined',
                    'parent_id': r.id,
                    'medical_expense': r.medical_expense,
                    'amount_rap': amount_rap,
                    'amount_ivm': amount_ivm,
                    'total_incomes': total_incomes,
                    'months_worked': months_worked,
                    'his_months_worked': his_months_worked,
                })]


class HrHnIsrRanges(models.Model):
    _name = "hr.hn.isr.ranges"
    _description = "ISR HN rangos"

    isr_id = fields.Many2one(string="ISR", comodel_name="hr.hn.isr")
    amount_from = fields.Float("Desde", required=True)
    amount_to = fields.Float("Hasta", required=True)
    rate = fields.Float("Tasa %", required=True)
    currency_id = fields.Many2one(string='Currency', comodel_name='res.currency', default=lambda self:self.env.user.company_id.currency_id.id, required=True)


class HrHnIsrAssign(models.TransientModel):
    _name = 'hr.hn.isr.assign'
    _description = 'Asignar ISR'

    def _get_available_contracts_domain(self):
        return [('company_id', '=', self.env.company.id)]

    def _get_employees(self):
        return self.env['hr.employee'].search(self._get_available_contracts_domain())

    department_id = fields.Many2one(string="Departamento", comodel_name="hr.department")
    schedule_pay = fields.Selection(string="Pago programado", selection=[('annually', 'Anualmente'),('semi-annually', 'Semestralmente'),('quarterly', 'Trimestral'),('bi-monthly', 'Bimestral'),('monthly', 'Mensual'),('bi-weekly', 'Quincenal'),('weekly', 'Semanalmente')])
    apply_in = fields.Selection([('first', 'Primera quincena'),('second', 'Segunda quincena'),('both', 'Ambas quincenas')], string="Aplicar en", default="both")
    employee_ids = fields.Many2many('hr.employee', 'hr_employee_isr_assign_rel', 'assign_id', 'employee_id', 'Employees', default=lambda self: self._get_employees(), required=True, compute='_compute_employee_ids', store=True, readonly=False)

    @api.depends('department_id','schedule_pay')
    def _compute_employee_ids(self):
        for wizard in self:
            domain = wizard._get_available_contracts_domain()
            if wizard.department_id:
                domain = expression.AND([
                    domain,
                    [('department_id', 'child_of', self.department_id.id)]
                ])
            if wizard.schedule_pay:
                domain = expression.AND([
                    domain,
                    [('contract_ids.schedule_pay', '=', self.schedule_pay)]
                ])
            wizard.employee_ids = self.env['hr.employee'].search(domain)

    def action_assign(self):
        if not self.employee_ids:
            raise ValidationError(_('No se puede asignar cuentas a reglas si no hay empleados seleccionados.'))
        
        for employee in self.employee_ids:
            contract_id = self.env['hr.contract'].search([('employee_id','=',employee.id),('state','=','open')], limit=1)
            isr_id = self.env['hr.hn.isr'].search([('state','=','active')])

            if not contract_id:
                raise ValidationError(f"El empleado {employee.name} no cuenta con un contrato vigente.")
            
            if self.schedule_pay != contract_id.schedule_pay:
                raise ValidationError(f"El empleado {employee.name} cuenta con un pago programado distinto al que se quiere aplicar.")
            
            if self.schedule_pay == 'semi-monthly':
                contract_id.write({'apply_isr':True, 'isr_id':isr_id.id, 'apply_in_isr':self.apply_in})

            else:
                contract_id.write({'apply_isr':True, 'isr_id':isr_id.id})

class HnIsrLine(models.Model):
    _name = 'hn.isr.line'
    _description = 'HnIsrLine'

    _rec_name = 'employee_id'
    _order = 'employee_id ASC'


    parent_id = fields.Many2one("hr.hn.isr", "Hn Settings")
    employee_id = fields.Many2one("hr.employee", "Empleado", required=True)
    contract_id = fields.Many2one("hr.contract", "Contrato")
    total_incomes = fields.Float("Salario Anual")
    amount_membership = fields.Float("Colegiaturas")
    medical_expense = fields.Float("Gastos Médicos")
    amount_rap = fields.Float("RAP")
    amount_ivm = fields.Float("Invalidez Vejez y Muerte")
    other_expenses = fields.Float("Otros Gastos")
    total_base = fields.Float("Total Base Impositiva", compute='_compute_isr_values')
    total_tax = fields.Float("Total Impuesto", compute='_compute_isr_values')
    isr_fee = fields.Float("Deducción", compute='_compute_isr_values')
    pay_periodicity = fields.Selection([('bi-weekly', 'Quincenal'), ('monthly', 'Mensual')], "Periodicidad Pago",default='bi-weekly')
    wage = fields.Float(string="Wage", readonly=True)
    other_income = fields.Float(string="Otros Ingresos")
    # base_pay = fields.Float(compute='_compute_base_pay', string="Base Pay")
    net_salary = fields.Float(string="Total Ingresos", compute='_compute_net_salary')
    company_id = fields.Many2one('res.company', default=lambda self: self.env.user.company_id)
    months_worked = fields.Integer(string="Meses trabajados")
    his_months_worked = fields.Integer(string="Meses trabajados HIS")
    months_to_divide = fields.Integer(string="Meses a Dividir", default=0)
    currency_id = fields.Many2one(string='Currency', comodel_name='res.currency', related='parent_id.currency_id')
    branch_name = fields.Char(string='Sucursal')
    total_detained = fields.Float("Total Impuesto Retenido")


    @api.depends('total_incomes', 'other_income')
    def _compute_net_salary(self):
        for r in self:
            r.net_salary = r.total_incomes + r.other_income

    @api.depends('total_incomes', 'other_income', 'medical_expense', 'amount_rap', 'amount_ivm', 'other_expenses', 'amount_membership', 'total_detained')
    def _compute_isr_values(self):
        for r in self:
            retention_total = 0
            total_base = r.total_incomes + r.other_income - r.medical_expense - r.amount_rap - r.amount_ivm - r.amount_membership - r.other_expenses
            for range in r.parent_id.range_ids:
                if range.rate > 0:
                    if total_base > range.amount_from:
                        if total_base < range.amount_to:
                            retention_total += ((total_base - range.amount_from) * range.rate)
                        else:
                            if range.amount_to > 0:
                                retention_total += ((range.amount_to - range.amount_from) * range.rate)
                            else:
                                retention_total += ((total_base - range.amount_from) * range.rate)
                    
            if (r.months_worked + r.his_months_worked) == 0:
                isr = ((retention_total - r.total_detained) / 1)
            else:
                isr = ((retention_total - r.total_detained) / (r.months_to_divide or 11))


            r.total_base = total_base
            r.total_tax = retention_total
            r.isr_fee = isr


