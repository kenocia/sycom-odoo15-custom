from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import io
import base64
import pandas as pd
import pytz
from datetime import datetime, timedelta

from openpyxl import load_workbook


class OvertimeApprovalWorkSchedule(models.Model):
    _name = "overtime.approval.work.schedule"
    _description = _("Aprobación de horas extra horario de trabajo")
    _inherit = ["mail.thread"]

    name = fields.Char(string="Nombre")

    state = fields.Selection(
        string=_("Estado"),
        selection=[
            ("draft", _("Borrador")),
            ("confirm", _("Confirmado")),
            ("done", _("Aprobado")),
            ("apply", _("Aplicado")),
            ("cancel", _("Cancelado")),
        ],
        default="draft",
        copy=False,
        tracking=True,
    )

    apply_in_week = fields.Selection(
        string="Aplicar en semana",
        selection=[
            ("week1", "Semana 1"),
            ("week2", "Semana 2"),
            ("week3", "Semana 3"),
            ("week4", "Semana 4"),
        ],
        default="week1",
    )

    apply_in = fields.Selection(
        [("first", "Primera quincena"), ("second", "Segunda quincena")],
        string="Aplicar en",
        default="first",
    )

    file = fields.Binary(
        string="Archivo",
        help="El formato de excel requerido debe contener 2 columnas, en la primera un encabezado de nombre de empleado y en la segunda monto",
    )

    schedule_pay = fields.Selection(
        string="Pago programado",
        selection=[
            ("annually", "Anualmente"),
            ("semi-annually", "Semestralmente"),
            ("quarterly", "Trimestral"),
            ("bi-monthly", "Bimestral"),
            ("monthly", "Mensual"),
            ("bi-weekly", "Quincenal"),
            ("weekly", "Semanalmente"),
        ],
    )

    start_date = fields.Date(
        string="Fecha de inicio",
        help="Fecha de inicio del proximo periodo de pago",
        required=True,
    )

    line_ids = fields.One2many(
        string="Lineas de aprobación de horas extra horario de trabajo",
        comodel_name="overtime.approval.work.schedule.line",
        inverse_name="approval_id",
    )


    approved_ids = fields.One2many(
        string="Lineas de aprobación de horas extra horario de trabajo aprobadas",
        comodel_name="overtime.approval.work.schedule.approved",
        inverse_name="approval_id"
    )
    
    overtime_hours_ids = fields.One2many(
        string="Registro de horas extra",
        comodel_name="overtime.hours",
        inverse_name="approval_id",
    )


    def action_draft(self):
        line = self.env['overtime.approval.work.schedule.approved']
        
        line.search([('approval_id','=',self.id)]).unlink()
        
        self.write({"state": "draft"})


    def action_confirm(self):
        approved = self.env['overtime.approval.work.schedule.approved']
        
        approved.search([('approval_id','=',self.id)]).unlink()
        values = []
        for line in self.line_ids:
            vals = {
                'employee_id': line.employee_id.id,
                'quantity_25': line.quantity_25,
                'quantity_50': line.quantity_50,
                'quantity_75': line.quantity_75,
                'line_id': line.id,
                'approval_id': self.id,
            }
            values.append(vals)
        approved.create(values)
        self.write({"state": "confirm"})


    def action_done(self):
        self.write({"state": "done"})


    def action_apply(self):
        self.write({"state": "apply"})


    def action_cancel(self):
        self.write({"state": "cancel"})

    def process_file(self):
        self.delete_lines()

        if not self.file:
            raise ValidationError("Debe cargar el archivo para poder procesarlo")
        
        try:
            # Leer el archivo binario de Odoo
            archivo_excel = io.BytesIO(base64.b64decode(self.file))
            wb = load_workbook(archivo_excel, data_only=True)
            sheet = wb.active  # Tomamos la hoja activa

            # Diccionario para acumular horas por empleado
            hours_employee = {}

            # Iteramos sobre las filas (ignorando la cabecera)
            for row in sheet.iter_rows(min_row=2, values_only=True):  
                employee = row[0]  # Columna de empleado
                entry_time = datetime.strptime(row[1], "%Y-%m-%d %H:%M:%S")
                exit_time = datetime.strptime(row[2], "%Y-%m-%d %H:%M:%S")
                description = row[3]  # Columna de descripción
                
                # Buscar empleado por identidad
                employee_id = self.env["hr.employee"].search(
                    [("identification_id", "=", employee)], limit=1
                )

                if not employee_id:
                    raise ValidationError(f'No se encontró el empleado con la identidad: {employee}')
                
                # Calcular horas extras
                hours_25, hours_50, hours_75 = self.calculate_overtime_hours(entry_time, exit_time)

                # Acumular horas por empleado
                if employee_id.id not in hours_employee:
                    hours_employee[employee_id.id] = {
                        "hours_25": 0,
                        "hours_50": 0,
                        "hours_75": 0,
                    }

                hours_employee[employee_id.id]["hours_25"] += hours_25
                hours_employee[employee_id.id]["hours_50"] += hours_50
                hours_employee[employee_id.id]["hours_75"] += hours_75

                # Guardar el registro de horas extras
                self.env["overtime.hours"].create({
                    "employee_id": employee_id.id,
                    "approval_id": self.id,
                    "entry_hour": entry_time + timedelta(hours=6),
                    "exit_hour": exit_time + timedelta(hours=6),
                    "description": description,
                })

            # Guardar las horas acumuladas en la base de datos
            for employee_id, hours in hours_employee.items():
                self.env["overtime.approval.work.schedule.line"].create({
                    "employee_id": employee_id,
                    "approval_id": self.id,
                    "quantity_25": hours["hours_25"],
                    "quantity_50": hours["hours_50"],
                    "quantity_75": hours["hours_75"],
                })

        except Exception as e:
            raise ValidationError(f"Error al procesar el archivo Excel: {str(e)}")

    # def process_file(self):
    #     self.delete_lines()
        
    #     if not self.file:
    #         raise ValidationError("Debe cargar el archivo para poder procesarlo")
    #     try:
    #         # Leer el archivo binario de Odoo
    #         archivo_excel = io.BytesIO(base64.b64decode(self.file))

    #         df = pd.read_excel(archivo_excel, engine="openpyxl")

    #         # Diccionario para acumular horas por empleado
    #         hours_employee = {}

    #         # itero las filas del archivo
    #         for index, row in df.iterrows():
    #             overtime_hours = self.env["overtime.hours"]
                
    #             employee = row["empleado"]
    #             entry_time = pd.to_datetime(row["hora_entrada"])
    #             exit_time = pd.to_datetime(row["hora_salida"])
    #             description = row["descripcion"]
                
    #             # busco el empleado por identidad
    #             employee_id = self.env["hr.employee"].search(
    #                 [("identification_id", "=", employee)], limit=1
    #             )
                
    #             # valido si existe el empleado
    #             if not employee_id:
    #                 raise ValidationError(f'No se encontró el empleado con la identidad: {employee}')
                    

    #             # Calcular horas extras
    #             hours_25, hours_50, hours_75 = self.calculate_overtime_hours(
    #                 entry_time, exit_time
    #             )

    #             # Acumular horas por empleado
    #             if employee_id.id not in hours_employee:
    #                 hours_employee[employee_id.id] = {
    #                     "hours_25": 0,
    #                     "hours_50": 0,
    #                     "hours_75": 0,
    #                 }

    #             hours_employee[employee_id.id]["hours_25"] += hours_25
    #             hours_employee[employee_id.id]["hours_50"] += hours_50
    #             hours_employee[employee_id.id]["hours_75"] += hours_75
                
    #             # guardo el registro de horas extras para mostrar el detalle
    #             # por empleado y guardo la entrada y salida con 6 horas de mas 
    #             # para no tener problema en la visualizacion de odoo
    #             overtime_hours.create({
    #                 "employee_id": employee_id.id,
    #                 "approval_id": self.id,
    #                 "entry_hour": entry_time + timedelta(hours=6),
    #                 "exit_hour": exit_time + timedelta(hours=6),
    #                 "description": description,
    #             })

    #         # Guardar los datos en la base de datos de Odoo
    #         for employee_id, hours in hours_employee.items():
    #             self.env["overtime.approval.work.schedule.line"].create(
    #                 {
    #                     "employee_id": employee_id,
    #                     "approval_id": self.id,
    #                     "quantity_25": hours["hours_25"],
    #                     "quantity_50": hours["hours_50"],
    #                     "quantity_75": hours["hours_75"],
    #                 }
    #             )

    #     except Exception as e:
    #         raise ValidationError(f"Error al procesar el archivo Excel")
        
        
    def delete_lines(self):
        # Eliminar registros para not tener duplicados
        self.line_ids.unlink()
        self.approved_ids.unlink()
        self.overtime_hours_ids.unlink()

    
    """
        funcion para calcular las horas extras
        cuyo rango de horas extras es de 25%, 50% y 75%
        se establece en el modulo de config.overtime.hours
    """
    def calculate_overtime_hours(self, entry_time, exit_time):
        # configuracion de rangos
        coh = self.env['config.overtime.hours'].search([('state', 'in', ['active'])], limit=1)
        
        # valido si hay configuracion de horas extras
        if not coh:
            raise ValidationError("No se ha configurado las horas extras.")
        
        # calculo las horas y minutos segun los rangos de horas extras
        hour_25_from = int(float(coh.hour_25_from))
        min_25_from = int((float(coh.hour_25_from) - hour_25_from) * 60)
        hour_25_to = int(float(coh.hour_25_to))
        min_25_to = int((float(coh.hour_25_to) - hour_25_to) * 60)
        
        hour_50_from = int(float(coh.hour_50_from))
        min_50_from = int((float(coh.hour_50_from) - hour_50_from) * 60)
        hour_50_to = int(float(coh.hour_50_to))
        min_50_to = int((float(coh.hour_50_to) - hour_50_to) * 60)
        
        hour_75_from = int(float(coh.hour_75_from))
        min_75_from = int((float(coh.hour_75_from) - hour_75_from) * 60)
        hour_75_to = int(float(coh.hour_75_to))
        min_75_to = int((float(coh.hour_75_to) - hour_75_to) * 60)
        
        # Definir los periodos de horas extras
        start_25 = entry_time.replace(hour=hour_25_from, minute=min_25_from, second=0, microsecond=0)
        end_25 = entry_time.replace(hour=hour_25_to, minute=min_25_to, second=0, microsecond=0)
        start_50 = entry_time.replace(hour=hour_50_from, minute=min_50_from, second=0, microsecond=0)
        end_50 = entry_time.replace(hour=hour_50_to, minute=min_50_to, second=0, microsecond=0)
        start_75 = entry_time.replace(hour=hour_75_from, minute=min_75_from, second=0, microsecond=0)
        end_75 = entry_time.replace(hour=hour_75_to, minute=min_75_to, second=0, microsecond=0)

        # Inicializar contadores
        hours_25 = hours_50 = hours_75 = timedelta()

        while entry_time < exit_time:
            if start_25 <= entry_time < end_25:
                hours_25 += timedelta(minutes=1)
            elif start_50 <= entry_time < end_50:
                hours_50 += timedelta(minutes=1)
            elif start_75 <= entry_time < end_75:
                hours_75 += timedelta(minutes=1)
            entry_time += timedelta(minutes=1)

        # retorno los valores
        return (
            hours_25.total_seconds() / 3600,
            hours_50.total_seconds() / 3600,
            hours_75.total_seconds() / 3600,
        )

    def apply_assignment(self):
        frequency_multiplier = {
            "annually": 12,
            "semi-annually": 6,
            "quarterly": 4,
            "bi-monthly": 2,
            "bi-weekly": 0.5,
            "daily": 1 / 30,
        }
        values = []
        bd = self.env["hr.hn.benefit.deduction"]
        for line in self.approved_ids:
            amount_25, amount_50, amount_75 = 0, 0, 0

            contract_id = self.env["hr.contract"].search(
                [("employee_id", "=", line.employee_id.id), ("state", "=", "open")],
                limit=1,
            )
            if not contract_id:
                raise ValidationError(
                    f"El empleado {line.employee_id.name} no cuenta con un contrato vigente."
                )

            hour_25 = self.env.ref("overtime_approval.salary_rule_extra_hour_25")
            hour_50 = self.env.ref("overtime_approval.salary_rule_extra_hour_50")
            hour_75 = self.env.ref("overtime_approval.salary_rule_extra_hour_75")

            benefit_deduction = bd.search(
                [
                    ("contract_id", "=", contract_id.id),
                    ("rule_id", "in", (hour_25.id, hour_50.id, hour_75.id)),
                ]
            )

            if benefit_deduction:
                raise ValidationError(
                    f"Ya existen horas extras registradas para el contrato de {line.employee_id.name}."
                )


            if self.schedule_pay != contract_id.schedule_pay:
                raise ValidationError(
                    f"El empleado {line.employee_id.name} cuenta con un pago programado distinto al que se quiere aplicar."
                )

            if (
                line.quantity_25 == 0
                and line.quantity_50 == 0
                and line.quantity_75 == 0
            ):
                raise ValidationError(
                    f"Por lo menos 1 de las 3 opciones de horas debe de ser mayor a 0."
                )

            if self.schedule_pay == "weekly":
                fee_amount_apply_25 = line.amount_25 / (1 / 4)
                fee_amount_apply_50 = line.amount_50 / (1 / 4)
                fee_amount_apply_75 = line.amount_75 / (1 / 4)
            else:
                fee_amount_apply_25 = line.amount_25 / frequency_multiplier.get(
                    self.schedule_pay, 1
                )
                fee_amount_apply_50 = line.amount_50 / frequency_multiplier.get(
                    self.schedule_pay, 1
                )
                fee_amount_apply_75 = line.amount_75 / frequency_multiplier.get(
                    self.schedule_pay, 1
                )

            if self.schedule_pay == "bi-weekly":
                amount_25 = fee_amount_apply_25 / 2
                amount_50 = fee_amount_apply_50 / 2
                amount_75 = fee_amount_apply_75 / 2

            elif self.schedule_pay == "weekly":
                weeks = 4
                amount_25 = fee_amount_apply_25 / weeks
                amount_50 = fee_amount_apply_50 / weeks
                amount_75 = fee_amount_apply_75 / weeks
            else:
                amount_25 = fee_amount_apply_25
                amount_50 = fee_amount_apply_50
                amount_75 = fee_amount_apply_75

            if line.quantity_25 > 0:
                vals = {
                    "category": "ALW",
                    "rule_id": hour_25.id,
                    "state": "progress",
                    "periodicity": "finite",
                    "fee_amount": amount_25,
                    "fee_amount_apply": line.amount_25,
                    "hour_quantity": line.quantity_25,
                    "schedule_pay": self.schedule_pay,
                    "apply_in_week": self.apply_in_week,
                    "apply_in": self.apply_in,
                    "contract_id": contract_id.id,
                    "start_date": self.start_date,
                    "fee_numbers": 1,
                }
                values.append(vals)

            if line.quantity_50 > 0:
                vals = {
                    "category": "ALW",
                    "rule_id": hour_50.id,
                    "state": "progress",
                    "periodicity": "finite",
                    "fee_amount": amount_50,
                    "fee_amount_apply": line.amount_50,
                    "hour_quantity": line.quantity_50,
                    "schedule_pay": self.schedule_pay,
                    "apply_in_week": self.apply_in_week,
                    "apply_in": self.apply_in,
                    "contract_id": contract_id.id,
                    "start_date": self.start_date,
                    "fee_numbers": 1,
                }
                values.append(vals)

            if line.quantity_75 > 0:
                vals = {
                    "category": "ALW",
                    "rule_id": hour_75.id,
                    "state": "progress",
                    "periodicity": "finite",
                    "fee_amount": amount_75,
                    "fee_amount_apply": line.amount_75,
                    "hour_quantity": line.quantity_75,
                    "schedule_pay": self.schedule_pay,
                    "apply_in_week": self.apply_in_week,
                    "apply_in": self.apply_in,
                    "contract_id": contract_id.id,
                    "start_date": self.start_date,
                    "fee_numbers": 1,
                }
                values.append(vals)

        bd.create(values)
        self.action_apply()


    def clean_extra_hour(self):
        contracts = self.env["hr.contract"].search(
            [("employee_id", "in", self.line_ids.employee_id.ids)]
        )
        hour_25 = self.env.ref("overtime_approval.salary_rule_extra_hour_25")
        hour_50 = self.env.ref("overtime_approval.salary_rule_extra_hour_50")
        hour_75 = self.env.ref("overtime_approval.salary_rule_extra_hour_75")
        bds = self.env["hr.hn.benefit.deduction"].search(
            [
                ("contract_id", "in", contracts.ids),
                ("rule_id", "in", (hour_25.id, hour_50.id, hour_75.id)),
            ]
        )

        # Mover registros a histórico y eliminarlos
        for bd in bds:
            # bd.write({"reason_unlink": "go_to_historical"})
            bd.with_context({"delete": True}).unlink()
            

    def unlink(self):
        for record in self:

            if self.env.user.has_group('overtime_approval.overtime_approval_root_group'):
                pass
            else:
                raise ValidationError(_('No tienes permitido eliminar el registro.'))

        return super(OvertimeApprovalWorkSchedule, self).unlink()

