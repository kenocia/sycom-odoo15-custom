from odoo import models, fields, api, _


class OvertimeHours(models.Model):
    _name = "overtime.hours"
    _description = _("Registro de horas extra")

    employee_id = fields.Many2one(
        string="Empleado", comodel_name="hr.employee", required=True
    )
    
    approval_id = fields.Many2one(
        string="Aprobación de horas extra horario de trabajo",
        comodel_name="overtime.approval.work.schedule",
        ondelete="cascade",
    )
    
    entry_hour = fields.Datetime(string="Hora de entrada", required=True)
    exit_hour = fields.Datetime(string="Hora de salida", required=True)
    description = fields.Text(string="Descripción")
