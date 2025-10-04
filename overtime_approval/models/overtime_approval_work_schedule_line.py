from odoo import models, fields, api, _
class OvertimeApprovalWorkScheduleLine(models.Model):
    _name = "overtime.approval.work.schedule.line"
    _description = _("Lineas de aprobación de horas extra por horario de trabajo")

    employee_id = fields.Many2one(
        string="Empleado", comodel_name="hr.employee", required=True
    )
    quantity_25 = fields.Float(string="H.E. 25%")
    quantity_50 = fields.Float(string="H.E. 50%")
    quantity_75 = fields.Float(string="H.E. 75%")
    amount_25 = fields.Float(string="Monto 25%", compute="_compute_amount", store=True)
    amount_50 = fields.Float(string="Monto 50%", compute="_compute_amount", store=True)
    amount_75 = fields.Float(string="Monto 75%", compute="_compute_amount", store=True)
    amount_total = fields.Float(
        string="Monto total", compute="_compute_amount", store=True
    )
    approval_id = fields.Many2one(
        string="Aprobación de horas extra horario de trabajo",
        comodel_name="overtime.approval.work.schedule",
    )

    @api.depends("employee_id", "quantity_25", "quantity_50", "quantity_75")
    def _compute_amount(self):
        for line in self:
            amount_25, amount_50, amount_75 = 0, 0, 0

            contract_id = self.env["hr.contract"].search(
                [("employee_id", "=", line.employee_id.id), ("state", "=", "open")]
            )

            # salario por hora
            # suponiendo que se trabajan 8 horas diarias y 30 días al mes
            amount_hour = contract_id.montly_salary / 240

            if line.quantity_25 > 0:
                amount_25 = (line.quantity_25 * amount_hour) * 1.25

            if line.quantity_50 > 0:
                amount_50 = (line.quantity_50 * amount_hour) * 1.50

            if line.quantity_75 > 0:
                amount_75 = (line.quantity_75 * amount_hour) * 1.75

            line.amount_25 = amount_25
            line.amount_50 = amount_50
            line.amount_75 = amount_75
            line.amount_total = amount_25 + amount_50 + amount_75
            
            
    def action_overtime_hours_detail(self):
        action = self.env["ir.actions.actions"]._for_xml_id("overtime_approval.overtime_hours_action")
        action['domain'] = [('employee_id', '=', self.employee_id.id),('approval_id', '=', self.approval_id.id)]

        return action