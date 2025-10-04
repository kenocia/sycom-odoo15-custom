from odoo import models, fields, api, _

class OvertimeApprovalWorkScheduleApproved(models.Model):
    _name = "overtime.approval.work.schedule.approved"
    _description = _("Lineas de aprobación de horas extra aprobadas")

    employee_id = fields.Many2one(
        string="Empleado", comodel_name="hr.employee", required=True
    )
    quantity_25 = fields.Float(string="Cantidad de horas 25%")
    quantity_50 = fields.Float(string="Cantidad de horas 50%")
    quantity_75 = fields.Float(string="Cantidad de horas 75%")
    amount_25 = fields.Float(string="Monto 25%", compute="_compute_amount", store=True)
    amount_50 = fields.Float(string="Monto 50%", compute="_compute_amount", store=True)
    amount_75 = fields.Float(string="Monto 75%", compute="_compute_amount", store=True)
    amount_total = fields.Float(
        string="Monto total", compute="_compute_amount", store=True
    )
    line_id = fields.Many2one(
        string="Lineas probación de horas extra horario de trabajo",
        comodel_name="overtime.approval.work.schedule.line",
    )
    approval_id = fields.Many2one(
        string="Aprobación de horas extra horario de trabajo",
        comodel_name="overtime.approval.work.schedule",
    )

    @api.onchange("quantity_25", "quantity_75", "quantity_75")
    def _onchange_quantity_25(self):
        for line in self:
            if line.quantity_25 > line.line_id.quantity_25:
                raise ValidationError(
                    _(
                        "La cantidad de horas a aprobar no puede ser mayor a la registrada."
                    )
                )

            if line.quantity_50 > line.line_id.quantity_50:
                raise ValidationError(
                    _(
                        "La cantidad de horas a aprobar no puede ser mayor a la registrada."
                    )
                )

            if line.quantity_75 > line.line_id.quantity_75:
                raise ValidationError(
                    _(
                        "La cantidad de horas a aprobar no puede ser mayor a la registrada."
                    )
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
            

    def write(self, vals):
        content = ""
        if vals.get("quantity_25"):
            content = f"La cantidad de horas al 25% del empleado {self.employee_id.name} ha cambiado a {vals.get('quantity_25')} \n"
            self.approval_id.message_post(body=content)

        if vals.get("quantity_50"):
            content = f"La cantidad de horas al 50% del empleado {self.employee_id.name} ha cambiado a {vals.get('quantity_50')} \n"
            self.approval_id.message_post(body=content)

        if vals.get("quantity_75"):
            content = f"La cantidad de horas al 75% del empleado {self.employee_id.name} ha cambiado a {vals.get('quantity_75')} \n"
            self.approval_id.message_post(body=content)

        res = super(OvertimeApprovalWorkScheduleApproved, self).write(vals)
        
        return res