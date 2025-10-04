# -*- coding: utf-8 -*-
# This module and its content is copyright of Technaureus Info Solutions Pvt. Ltd.
# - © Technaureus Info Solutions Pvt. Ltd 2020. All rights reserved.

from odoo import api, fields, models, _
from ..zk import ZK
from odoo.exceptions import ValidationError, UserError
import base64
from io import BytesIO
import io
from pathlib import Path

import xlsxwriter
import random
import xlwt
from xlsxwriter import workbook

from odoo import api, fields, models, _
from odoo.addons.base.models.res_partner import _tz_get
import pytz
from datetime import datetime
from ..zk import ZK
from odoo.exceptions import UserError, ValidationError

from odoo import api, fields, models


class BiometricDeviceWizard(models.TransientModel):
    _name = 'biometric.device.wizard'
    _description = 'biometric device wizard'

    biometric_id = fields.Many2one('biometric.config', string='Biometric Device', required=True)
    operation_type = fields.Selection([('update', 'Update'), ('scan', 'Scan'), ('remove', 'Remove')], string="Type")

    def confirm_update_with_biometric(self):
        employee_id = self._context.get('active_id')
        employee = self.env['hr.employee'].search([('id', '=', employee_id)])
        biometric_attendance_id = ''
        for line in employee.biometric_device_ids:
            biometric_attendance_id = line.biometric_attendance_id
        ip = self.biometric_id.device_ip
        port = self.biometric_id.port
        password = self.biometric_id.device_password
        zk = ZK(ip, port, password=password)
        conn = zk.connect()
        if conn:
            users = zk.get_users()
            valid = False
            if users:
                for user in users:
                    if user.user_id == biometric_attendance_id:
                        valid = True
                if valid == True:
                    raise ValidationError("Already in machine")
                else:
                    if biometric_attendance_id:
                        zk.set_user(int(biometric_attendance_id), employee.name, 0, '', '', biometric_attendance_id)
                    else:
                        self.update_employee()
            else:
                if biometric_attendance_id:
                    zk.set_user(int(biometric_attendance_id), employee.name, 0, '', '', biometric_attendance_id)
                else:
                    self.update_employee()
            zk.disconnect()
        else:
            raise ValidationError("Connection failed")

    def update_employee(self):
        uid_list = []
        user_id_list = []
        ip = self.biometric_id.device_ip
        port = self.biometric_id.port
        password = self.biometric_id.device_password
        zk = ZK(ip, port, password=password)
        conn = zk.connect()
        if conn:
            zk.disable_device()
            zk.enable_device()
            users = zk.get_users()
            if users:
                for user in users:
                    uid_list.append(user.uid)
                    user_id_list.append(int(user.user_id))
                uid_list.sort()
                user_id_list.sort()
            uid = uid_list[-1]
            user_id = user_id_list[-1]
            employee_id = self._context.get('active_id')
            employee = self.env['hr.employee'].search([('id', '=', employee_id)])
            biometric_device = employee.biometric_device_ids.search(
                [('employee_id', '=', employee.id), ('device_id', '=', self.biometric_id.id)])
            if not biometric_device:
                uid += 1
                user_id += 1
                employee.biometric_device_ids = [(0, 0, {
                    'employee_id': employee.id,
                    'biometric_attendance_id': user_id,
                    'device_id': self.biometric_id.id,
                })]
                zk.set_user(uid, employee.name, 0, '', '', str(user_id))
        else:
            raise ValidationError("Connection Failed")

    def confirm_scan_with_biometric(self):
        employee_id = self._context.get('active_id')
        employee = self.env['hr.employee'].search([('id', '=', employee_id)])
        biometric_attendance_id = ''
        for attendance_id in employee.biometric_device_ids:
            biometric_attendance_id = attendance_id.biometric_attendance_id
        ip = self.biometric_id.device_ip
        port = self.biometric_id.port
        password = self.biometric_id.device_password
        zk = ZK(ip, port, password=password)
        conn = zk.connect()
        if conn:
            users = zk.get_users()
            valid = False
            if users:
                for user in users:
                    if user.user_id == biometric_attendance_id:
                        valid = True
                if valid == True:
                    try:
                        zk.enroll_user(uid=int(biometric_attendance_id), user_id=str(biometric_attendance_id))
                    except Exception as e:
                        raise UserError(_(e))
                    raise ValidationError("Place your finger on the Biometric Device")
                else:
                    raise ValidationError("Not in Machine")
            else:
                raise ValidationError("No Users Log")
        else:
            raise ValidationError("Connection failed")

    def remove_employee_from_biometric(self):
        employee_id = self._context.get('active_id')
        employee = self.env['hr.employee'].search([('id', '=', employee_id)])
        biometric_attendance_id = ''
        for attendance_id in employee.biometric_device_ids:
            biometric_attendance_id = attendance_id.biometric_attendance_id
        ip = self.biometric_id.device_ip
        port = self.biometric_id.port
        password = self.biometric_id.device_password
        zk = ZK(ip, port, password=password)
        conn = zk.connect()
        if conn:
            users = zk.get_users()
            valid = False
            if users:
                for user in users:
                    if user.user_id == biometric_attendance_id:
                        valid = True
                if valid == True:
                    zk.delete_user(user_id=str(biometric_attendance_id))
                    biometric_device = employee.biometric_device_ids.search(
                        [('biometric_attendance_id', '=', biometric_attendance_id),
                         ('device_id', '=', self.biometric_id.id)])
                    biometric_device.unlink()
                else:
                    raise ValidationError("Not in Machine")
            else:
                raise ValidationError("No Users Log")
        else:
            raise ValidationError("Connection failed")


class SuccessWizard(models.TransientModel):
    _name = 'success.wizard'
    _description = 'success wizard'

    carrier_xlsx_document = fields.Char()
    report_file = fields.Binary('File', readonly=True)
    report_name = fields.Text(string='File Name')
    is_printed = fields.Boolean('Printed', default=False)

    def export_attendance_xlsx(self):
        employee = self.env['hr.attendance'].search([])
        filename = 'Account Report' + '.xlsx'
        workbook = xlwt.Workbook()
        worksheet = workbook.add_sheet('Account Report')
        title = xlwt.easyxf(
            'font:height 400, bold True, name Arial; align: horiz center, vert center;pattern: pattern solid, fore_colour gray25;')

        sub_title = xlwt.easyxf(
            'font: bold True, name Arial; align: horiz center, vert center')
        sub_title2 = xlwt.easyxf(
            'font:name Arial;align: horiz center, vert center')
        worksheet.write_merge(0, 0, 0,3," Attendance Sheet",title)
        worksheet.write(1, 0, "Name of Employee",sub_title)
        worksheet.write(1, 1, "Check In", sub_title)
        worksheet.write(1, 2, "Check Out", sub_title)
        worksheet.write(1, 3, "Difference", sub_title)
        worksheet.row(0).height = 500
        worksheet.col(0).width=7000
        worksheet.col(1).width = 8000
        worksheet.col(2).width = 8000
        worksheet.col(3).width = 7000

        row = 3
        for i in employee:
            print(i.employee_id.display_name)
            in_dt = i.check_in
            in_time = in_dt.strftime("%m/%d/%Y, %H:%M:%S")
            out_dt = i.check_out
            out_time = out_dt.strftime("%m/%d/%Y, %H:%M:%S")
            worksheet.write(row, 0,i.employee_id.name, sub_title2)
            worksheet.write(row, 1, in_time, sub_title2)
            worksheet.write(row, 2, out_time, sub_title2)
            answer = i.in_out_diff
            diff = "{:0.2f}".format(answer)
            worksheet.write(row, 3, diff, sub_title2)
            row += 1

        fp = io.BytesIO()
        workbook.save(fp)
        expire_id = self.env['excel.report'].create({
            'excel_file': base64.encodebytes(fp.getvalue()),
            'file_name': filename
        })
        fp.close()
        return {
            'view_mode': 'form',
            'res_id': expire_id.id,
            'res_model': 'excel.report',
            'type': 'ir.actions.act_window',
            'target': 'new',
        }

class EmployeeSyncWizard(models.TransientModel):
    _name = 'employee.sync.wizard'
    _description = 'employee sync wizard'
