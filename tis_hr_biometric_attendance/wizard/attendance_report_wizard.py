# -*- coding: utf-8 -*-
# This module and its content is copyright of Technaureus Info Solutions Pvt. Ltd.
# - © Technaureus Info Solutions Pvt. Ltd 2019. All rights reserved.

from odoo import api, fields, models, _
from datetime import datetime, time, timedelta
import base64
import pytz
import math
from dateutil.relativedelta import relativedelta
from odoo.tools.misc import xlsxwriter
import io


class AttendanceReportWizard(models.TransientModel):
    _name = 'attendance.report.wizard'
    _description = 'attendance report wizard'

    report_from = fields.Selection([('attend', 'From Attendance'),
                                    ('log', 'From Log')],
                                   string='Report', required=True, default='attend')
    date_from = fields.Datetime('From', required=True, default=datetime.today())
    date_to = fields.Datetime('To', required=True, default=datetime.today())
    is_summery_report = fields.Boolean('Is Summery Report')
    report_file = fields.Binary('File', readonly=True)
    report_name = fields.Text(string='File Name')
    is_printed = fields.Boolean('Printed', default=False)

    @api.onchange('report_from')
    def onchange_report(self):
        day = datetime.today().day
        date_from = datetime.today() + relativedelta(day=day - 1, hour=00, minute=00, second=00)
        date_to = datetime.today() + relativedelta(day=day - 1, hour=23, minute=59, second=59)
        self.date_from = date_from.strftime("%Y-%m-%d %H:%M:%S")
        self.date_to = date_to.strftime("%Y-%m-%d %H:%M:%S")

    # @api.multi
    def export_attendance_xlsx(self, fl=None):
        if fl == None:
            fl = ''
        if self.report_from == 'log':
            date_from = self.convert_timezone(self.date_from)
            date_to = self.convert_timezone(self.date_to)
            domain = [('punching_time', '>=', date_from),
                      ('punching_time', '<=', date_to)]
            attendance_logs = self.env['attendance.log'].search(domain)
            fl = self.print_attendance_logs(attendance_logs)
        elif self.report_from == 'attend':
            date_from = self.convert_timezone(self.date_from)
            date_to = self.convert_timezone(self.date_to)
            domain = ['|',
                      '&', ('check_in', '>=', date_from), ('check_out', '<=', date_to),
                      '&', '&', ('check_in', '>=', date_from), ('check_in', '<=', date_to), ('check_out', '=', False)]
            attendances = self.env['hr.attendance'].search(domain)
            employee_list = attendances.mapped('employee_id')
            datetime_list = attendances.mapped('check_in')
            date_list = []
            for rec in datetime_list:
                date_list.append(rec.date())
            empl_list = []
            for rec in employee_list:
                empl_list.append(rec)
            res_date = []
            [res_date.append(x) for x in date_list if x not in res_date]
            res_empl = []
            [res_empl.append(x) for x in empl_list if x not in res_empl]
            attdnce = []
            for rec_date in res_date:
                list_date = []
                for rec in attendances:
                    if rec.check_in.date() == rec_date:
                        list_date.append(rec)
                for rec_user in res_empl:
                    list_empl = []
                    final_check_in = []
                    final_check_out = []
                    for rec_date in list_date:
                        if rec_user.id == rec_date.employee_id.id:
                            list_empl.append(rec_date)
                    sum_in_out_diiference = 0
                    for empl_time in list_empl:
                        sum_in_out_diiference = sum_in_out_diiference + empl_time.in_out_diff
                        if empl_time.check_in:
                            final_check_in.append(empl_time.check_in)
                        else:
                            final_check_in.append(False)
                        if empl_time.check_out:
                            final_check_out.append(empl_time.check_out)
                        else:
                            final_check_out.append(False)
                    if list_empl:
                        if final_check_in[-1] and final_check_out[0]:
                            check_in = datetime.strptime(str(final_check_in[-1]), '%Y-%m-%d %H:%M:%S')
                            check_out = datetime.strptime(str(final_check_out[0]), '%Y-%m-%d %H:%M:%S')
                            diff1 = check_out - check_in
                            total_seconds = diff1.seconds
                            diff2 = total_seconds / 3600.0
                            sum_in_out_diiference = diff2
                        else:
                            sum_in_out_diiference = 0
                        if final_check_in[-1] and final_check_out[0]:
                            if final_check_in[-1].date() != final_check_out[0].date():
                                sum_in_out_diiference = 0
                                final_check_out[0] = False

                        vals = {
                            'employee_id': rec_user.name,
                            'check_in': final_check_in[-1],
                            'check_out': final_check_out[0],
                            'in_out_diff': sum_in_out_diiference,
                        }
                        attdnce.append(vals)

            is_summery = self.is_summery_report
            if self.is_summery_report:
                fl = self.print_attendance_records(attdnce, is_summery)
            else:
                fl = self.print_attendance_records(attendances, is_summery)

        output = base64.encodebytes(fl[1])
        context = self.env.args
        ctx = dict(context[2])
        ctx.update({'report_file': output})
        ctx.update({'file': fl[0]})
        self.report_name = fl[0]
        self.report_file = ctx['report_file']
        self.is_printed = True

        return {
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'attendance.report.wizard',
            'target': 'new',
            'context': ctx,
            'res_id': self.id,
        }

    # @api.multi
    def action_back(self):
        if self._context is None:
            self._context = {}
        self.is_printed = False
        result = {
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'attendance.report.wizard',
            'target': 'new',
        }
        return result

    # @api.multi
    def print_attendance_records(self, attendances, is_summery):
        if is_summery:
            str_date1 = str(self.date_from)
            date1 = self.new_timezone(self.date_from).date()
            day1 = date1.strftime('%d')
            month1 = date1.strftime('%B')
            year1 = date1.strftime('%Y')
            str_date2 = str(self.date_to)
            date2 = self.new_timezone(self.date_to).date()
            day2 = date2.strftime('%d')
            month2 = date2.strftime('%B')
            year2 = date2.strftime('%Y')
            fl = 'Attendance from ' + day1 + '-' + month1 + '-' + year1 + ' to ' + day2 + '-' + month2 + '-' + year2 + '(' + str(
                datetime.today()) + ')' + '.xlsx'
            output = io.BytesIO()
            workbook = xlsxwriter.Workbook(output)
            worksheet = workbook.add_worksheet('Sheet 1')
            worksheet.set_landscape()

            bold = workbook.add_format({'bold': True, 'border': 1,
                                        'align': 'center'})
            font_left = workbook.add_format({'align': 'left',
                                             'border': 1,
                                             'font_size': 12})
            font_center = workbook.add_format({'align': 'center',
                                               'border': 1,
                                               'valign': 'vcenter',
                                               'font_size': 12})
            font_bold_center = workbook.add_format({'align': 'center',
                                                    'border': 1,
                                                    'valign': 'vcenter',
                                                    'font_size': 12,
                                                    'bold': True})
            border = workbook.add_format({'border': 1})

            worksheet.set_column('E:XFD', None, None, {'hidden': True})
            worksheet.set_column('A:E', 20, border)
            worksheet.set_row(0, 20)
            worksheet.merge_range('A1:E1',
                                  "Attendance sheet from " + day1 + '-' + month1 + '-' + year1 + ' to ' + day2 + '-' + month2 + '-' + year2,
                                  bold)

            row = 2
            col = 0
            worksheet.merge_range(row, col, row + 1, col + 1, "Name of Employee", font_bold_center)
            worksheet.merge_range(row, col + 2, row + 1, col + 2, "Check In", font_bold_center)
            worksheet.merge_range(row, col + 3, row + 1, col + 3, "Check_out", font_bold_center)
            worksheet.merge_range(row, col + 4, row + 1, col + 4, "Difference", font_bold_center)

            row += 2
            for attendance in attendances:
                worksheet.merge_range(row, col, row, col + 1, attendance['employee_id'], font_left)
                if attendance['check_in']:
                    check_in = self.convert_timezone(attendance['check_in'])
                else:
                    attendance['in_out_diff'] = 0
                    check_in = '***No Check In***'
                worksheet.write(row, col + 2, check_in, font_center)
                if attendance['check_out']:
                    check_out = self.convert_timezone(attendance['check_out'])
                else:
                    attendance['in_out_diff'] = 0
                    check_out = '***No Check Out***'

                worksheet.write(row, col + 3, check_out, font_center)

                factor = attendance['in_out_diff'] < 0 and -1 or 1
                val = abs(attendance['in_out_diff'])
                hour, minute = (factor * int(math.floor(val)), int(round((val % 1) * 60)))
                if minute == 60:
                    hour += 1
                    minute = 0
                diff = ''
                str_min = ''
                if minute <= 9:
                    str_min = '0' + str(minute)
                else:
                    str_min = str(minute)
                if hour <= 9:
                    diff = '0' + str(hour) + ':' + str_min
                else:
                    diff = str(hour) + ':' + str_min

                worksheet.write(row, col + 4, diff, font_center)
                row += 1

            workbook.close()
            xlsx_data = output.getvalue()
            return [fl, xlsx_data]
        else:
            str_date1 = str(self.date_from)
            date1 = self.new_timezone(self.date_from).date()
            day1 = date1.strftime('%d')
            month1 = date1.strftime('%B')
            year1 = date1.strftime('%Y')
            str_date2 = str(self.date_to)
            date2 = self.new_timezone(self.date_to).date()
            day2 = date2.strftime('%d')
            month2 = date2.strftime('%B')
            year2 = date2.strftime('%Y')
            fl = 'Attendance from ' + day1 + '-' + month1 + '-' + year1 + ' to ' + day2 + '-' + month2 + '-' + year2 + '(' + str(
                datetime.today()) + ')' + '.xlsx'
            output = io.BytesIO()
            workbook = xlsxwriter.Workbook(output)
            worksheet = workbook.add_worksheet('Sheet 1')
            worksheet.set_landscape()

            bold = workbook.add_format({'bold': True, 'border': 1,
                                        'align': 'center'})
            font_left = workbook.add_format({'align': 'left',
                                             'border': 1,
                                             'font_size': 12})
            font_center = workbook.add_format({'align': 'center',
                                               'border': 1,
                                               'valign': 'vcenter',
                                               'font_size': 12})
            font_bold_center = workbook.add_format({'align': 'center',
                                                    'border': 1,
                                                    'valign': 'vcenter',
                                                    'font_size': 12,
                                                    'bold': True})
            border = workbook.add_format({'border': 1})

            worksheet.set_column('E:XFD', None, None, {'hidden': True})
            worksheet.set_column('A:E', 20, border)
            worksheet.set_row(0, 20)
            worksheet.merge_range('A1:E1',
                                  "Attendance sheet from " + day1 + '-' + month1 + '-' + year1 + ' to ' + day2 + '-' + month2 + '-' + year2,
                                  bold)

            row = 2
            col = 0
            worksheet.merge_range(row, col, row + 1, col + 1, "Name of Employee", font_bold_center)
            worksheet.merge_range(row, col + 2, row + 1, col + 2, "Check In", font_bold_center)
            worksheet.merge_range(row, col + 3, row + 1, col + 3, "Check_out", font_bold_center)
            worksheet.merge_range(row, col + 4, row + 1, col + 4, "Difference", font_bold_center)

            row += 2
            for attendance in attendances:
                worksheet.merge_range(row, col, row, col + 1, attendance.employee_id.name, font_left)
                if attendance.check_in:
                    check_in = self.convert_timezone(attendance.check_in)
                else:
                    check_in = '***No Check In***'
                worksheet.write(row, col + 2, check_in, font_center)
                if attendance.check_out:
                    check_out = self.convert_timezone(attendance.check_out)
                else:
                    check_out = '***No Check Out***'

                worksheet.write(row, col + 3, check_out, font_center)

                factor = attendance.in_out_diff < 0 and -1 or 1
                val = abs(attendance.in_out_diff)
                hour, minute = (factor * int(math.floor(val)), int(round((val % 1) * 60)))
                if minute == 60:
                    hour += 1
                    minute = 0
                diff = ''
                str_min = ''
                if minute <= 9:
                    str_min = '0' + str(minute)
                else:
                    str_min = str(minute)
                if hour <= 9:
                    diff = '0' + str(hour) + ':' + str_min
                else:
                    diff = str(hour) + ':' + str_min

                worksheet.write(row, col + 4, diff, font_center)
                row += 1

            workbook.close()
            xlsx_data = output.getvalue()
            return [fl, xlsx_data]

    # @api.one
    def convert_timezone(self, time):
        user_tz = self.env.user.tz or str(pytz.utc)
        local = pytz.timezone(user_tz)
        display_date_result = datetime.strftime(pytz.utc.localize(time, is_dst=0).astimezone(
            local), "%Y-%m-%d %H:%M:%S")
        return display_date_result

    def new_timezone(self, time):
        user_tz = self.env.user.tz or str(pytz.utc)
        local = pytz.timezone(user_tz)
        display_date_result = pytz.utc.localize(time, is_dst=0).astimezone(
            local)
        return display_date_result

    # @api.multi
    def print_attendance_logs(self, logs):
        str_date1 = str(self.date_from)
        date1 = datetime.strptime(str(str_date1), '%Y-%m-%d %H:%M:%S').date()
        day1 = date1.strftime('%d')
        month1 = date1.strftime('%B')
        year1 = date1.strftime('%Y')
        str_date2 = str(self.date_to)
        date2 = datetime.strptime(str(str_date2), '%Y-%m-%d %H:%M:%S').date()
        day2 = date2.strftime('%d')
        month2 = date2.strftime('%B')
        year2 = date2.strftime('%Y')
        fl = 'Attendance Log from ' + day1 + '-' + month1 + '-' + year1 + ' to ' + day2 + '-' + month2 + '-' + year2 + '(' + str(
            datetime.today()) + ')' + '.xlsx'
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet('Sheet 1')
        worksheet.set_landscape()

        bold = workbook.add_format({'bold': True, 'border': 1,
                                    'align': 'center'})
        font_left = workbook.add_format({'align': 'left',
                                         'border': 1,
                                         'font_size': 12})
        font_center = workbook.add_format({'align': 'center',
                                           'border': 1,
                                           'valign': 'vcenter',
                                           'font_size': 12})
        font_bold_center = workbook.add_format({'align': 'center',
                                                'border': 1,
                                                'valign': 'vcenter',
                                                'font_size': 12,
                                                'bold': True})
        border = workbook.add_format({'border': 1})

        worksheet.set_column('E:XFD', None, None, {'hidden': True})
        worksheet.set_column('A:E', 20, border)
        worksheet.set_row(0, 20)
        worksheet.merge_range('A1:E1',
                              "Attendance Log from " + day1 + '-' + month1 + '-' + year1 + ' to ' + day2 + '-' + month2 + '-' + year2,
                              bold)

        row = 2
        col = 0
        worksheet.merge_range(row, col, row + 1, col + 1, "Name of Employee", font_bold_center)
        worksheet.merge_range(row, col + 2, row + 1, col + 2, "Punching Time", font_bold_center)
        worksheet.merge_range(row, col + 3, row + 1, col + 3, "Status", font_bold_center)
        worksheet.merge_range(row, col + 4, row + 1, col + 4, "Device", font_bold_center)

        row += 2
        for log in logs:
            worksheet.merge_range(row, col, row, col + 1, log.employee_id.name, font_left)
            if log.punching_time:
                punching_time = self.convert_timezone(log.punching_time)
            else:
                punching_time = ['***No Status***']
            worksheet.write(row, col + 2, punching_time, font_center)
            if log.status == "0":
                status = 'Check In'
            elif log.status == "1":
                status = 'Check Out'
            else:
                status = 'punched'
            worksheet.write(row, col + 3, status, font_center)
            worksheet.write(row, col + 4, log.device, font_center)
            row += 1

        workbook.close()
        xlsx_data = output.getvalue()
        return [fl, xlsx_data]
