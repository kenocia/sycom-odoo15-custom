odoo.define('payroll_hn.PayrollReport', function(require) {
    "use strict";

    var AbstractAction = require('web.AbstractAction');
    var core = require('web.core');
    var QWeb = core.qweb;
    var ajax = require('web.ajax');
    var rpc = require('web.rpc');
    let assembly_request_graph;
    let workshop_orders_by_stage_graph;
    var PayrollReport = AbstractAction.extend({
        template: 'PayrollReport',
        events: {
            'click #lot_search': 'lot_search',
            'click #export_xlsx': 'export_xlsx',
        },

        init: function(parent, context) {
            this._super(parent, context);
            this.dashboards_templates = ['PayrollReport'];
        },


        willStart: function() {
            var self = this;
            return $.when(ajax.loadLibs(this), this._super()).then(function() {
                return self.fetch_data();
            });
        },

        export_xlsx: function () {
            var self = this;
            var lot_text = $('#lot_text').val();
            ajax.rpc('/payroll_hn/export_xlsx', {
                'data': JSON.stringify({ 'lot_text': lot_text })
            }).then(function(data){
                console.log(data);
                if (data.url) {
                    window.location.href = data['url'];
                } else {
                    console.log('No se pudo generar el archivo.');
                }
            })
        },

        lot_search: function() {
            var self = this;
            var lot_text = $('#lot_text').val();
            ajax.rpc('/payroll_hn/lot_search', {
                'data': { 'lot_text': lot_text }
            }).then(function(data) {
                var payrollTable = $('#payroll_table');
                payrollTable.empty();
                
                var headerRow = `
                    <tr class="w-100">
                        <th rowspan="2" class="l-10 left">No.</th>
                        <th rowspan="2" class="l-10 left">Nombre y apellidos</th>
                        <th rowspan="2" class="center">Salario base</th>
                `
                // Verifico si hay beneficios
                if (data['benefits'].length > 0) {
                    headerRow += `
                        <th colspan="${data['benefits'].length}" class="center">Beneficios</th>
                    `
                }
                headerRow += `
                        <th rowspan="2" class="center">Salario bruto</th>
                        <th colspan="${data['deductions'].length}" class="center">Deducciones</th>
                        <th rowspan="2" class="center">Salario Neto</th>
                    </tr>
                `;
                headerRow += `
                    <tr class="w-100">
                `;
                data['benefits'].forEach(function(benefit) {
                    headerRow += `
                        <th class="center">${benefit}</th>
                    `;
                });

                data['deductions'].forEach(function(deduction) {
                    headerRow += `
                        <th class="center">${deduction}</th>
                    `;
                });
                headerRow += `
                    </tr>
                `;

                payrollTable.append(headerRow);

                var row = ``
                var count = 0
                var totals_benefits = Array(data['benefits'].length).fill(0);
                var totals_deductions = Array(data['deductions'].length).fill(0);
                
                // totales generales
                var total_salary_basic = 0
                var total_salary_gross = 0
                var total_salary_net = 0

                data['employees'].forEach(function(employee) {
                    total_salary_basic += employee.salary

                    var amount = 0
                    var salary_gross = employee.salary
                    var salary_net = 0
                    count += 1
                    var formattedAmountSalary = employee.salary.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2,});
                    row += `
                        <tr class="w-100">
                            <td class="l-10 left">${count}</td>
                            <td class="l-10 left">${employee.employee}</td>
                            <td class="right r-10">${formattedAmountSalary}</td>
                    `;
                    employee.rules[0].benefits.forEach(function(rule, index) {
                        var formattedAmount = rule.amount.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2,});
                        salary_gross += rule.amount
                        row += `
                            <td class="right r-10">${formattedAmount}</td>
                        `
                        amount += rule.amount
                        totals_benefits[index] += rule.amount;
                    });
                    var formattedSalaryGross = salary_gross.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2,});
                    row += `
                            <td class="right r-10">${formattedSalaryGross}</td>
                    `;
                    total_salary_gross += salary_gross
                    salary_net = salary_gross
                    employee.rules[0].deductions.forEach(function(rule, index) {
                        var formattedAmount = rule.amount.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2,});
                        salary_net -= rule.amount
                        row += `
                            <td class="right r-10">${formattedAmount}</td>
                        `
                        amount += rule.amount
                        totals_deductions[index] += rule.amount;
                    });
                    total_salary_net += salary_net
                    var formattedSalaryNet = salary_net.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2,});
                    row += `
                            <td class="right r-10">${formattedSalaryNet}</td>
                        </tr>
                    `;
                });

                payrollTable.append(row);

                var totalsRow = `
                    <tr class="w-100">
                        <th colspan="2" class="center">Totales</th>
                `;
                var formattedTotalSalaryBasic = total_salary_basic.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2,});
                
                totalsRow += `
                        <th class="right r-10">${formattedTotalSalaryBasic}</th>
                `;

                totals_benefits.forEach(function(total) {
                    var formattedTotal = total.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2,});

                    totalsRow += `
                        <th class="right r-10">${formattedTotal}</th>
                    `;
                });

                var formattedTotalSalaryGross = total_salary_gross.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2,});
                
                totalsRow += `
                        <th class="right r-10">${formattedTotalSalaryGross}</th>
                `;

                totals_deductions.forEach(function(total) {
                    var formattedTotal = total.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2,});

                    totalsRow += `
                        <th class="right r-10">${formattedTotal}</th>
                    `;
                });

                var formattedTotalSalaryNet = total_salary_net.toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2,});

                totalsRow += `
                        <th class="right r-10">${formattedTotalSalaryNet}</th>
                    </tr>
                `;

                payrollTable.append(totalsRow);
            });
        },


        fetch_data: function() {
            var self = this;
            var test = 0
            return $.when(test);
        },

    });

    core.action_registry.add('payroll_report', PayrollReport);

    return PayrollReport;
});