odoo.define('payroll_hn.DeductionsReport', function(require) {
    "use strict";

    var AbstractAction = require('web.AbstractAction');
    var core = require('web.core');
    var QWeb = core.qweb;
    var ajax = require('web.ajax');
    var rpc = require('web.rpc');
    let assembly_request_graph;
    let workshop_orders_by_stage_graph;
    var DeductionsReport = AbstractAction.extend({
        template: 'DeductionsReport',
        events: {
            'click #lot_search': 'lot_search',
        },

        init: function(parent, context) {
            this._super(parent, context);
            this.dashboards_templates = ['DeductionsReport'];
        },


        willStart: function() {
            var self = this;
            return $.when(ajax.loadLibs(this), this._super()).then(function() {
                return self.fetch_data();
            });
        },

        lot_search: function() {
            var self = this;
            var lot_text = $('#lot_text').val();
            ajax.rpc('/payroll_hn/lot_deduction_search', {
                'data': { 'lot_text': lot_text }
            }).then(function(data) {
                var payrollTable = $('#payroll_table');
                payrollTable.empty();

                var headerRow = `
                    <tr class="w-100">
                        <th class="l-10 left">No.</th>
                        <th class="l-10 left">Nombre y apellidos</th>
                `
                data['deductions'].forEach(function(deduction) {
                    headerRow += `
                        <th class="center">${deduction}</th>
                    `
                });

                headerRow += `
                        <th class="center">Total</th>
                    </tr>
                `;

                payrollTable.append(headerRow);

                var row = ``
                var count = 0
                var totals = Array(data['deductions'].length).fill(0);

                data['employees'].forEach(function(employee) {
                    var amount = 0
                    count += 1
                    row += `
                        <tr class="w-100">
                            <td class="l-10 left">${count}</td>
                            <td class="l-10 left">${employee.employee}</td>
                    `
                    employee.rules.forEach(function(rule, index) {
                        if (rule.amount == -0){
                            rule.amount = 0
                        }
                        var formattedAmount = rule.amount.toLocaleString('en-US', {
                            minimumFractionDigits: 2,
                            maximumFractionDigits: 2,
                        });

                        row += `
                            <td class="right r-10">${formattedAmount}</td>
                        `
                        amount += rule.amount
                        totals[index] += rule.amount;
                    });
                    
                    var formattedTotalAmount = amount.toLocaleString('en-US', {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2,
                    });

                    row += `
                            <td class="right r-10">${formattedTotalAmount}</td>
                        </tr>
                    `
                });

                payrollTable.append(row);

                var amount_total = 0

                var totalsRow = `
                    <tr class="w-100">
                        <th colspan="2" class="center">Totales</th>
                `;
                totals.forEach(function(total) {
                    var formattedTotal = total.toLocaleString('en-US', {
                        minimumFractionDigits: 2,
                        maximumFractionDigits: 2,
                    });

                    amount_total += total 

                    totalsRow += `
                        <th class="right r-10">${formattedTotal}</th>
                    `;
                });

                var formattedAmountTotal = amount_total.toLocaleString('en-US', {
                    minimumFractionDigits: 2,
                    maximumFractionDigits: 2,
                });

                totalsRow += `
                        <th class="right r-10">${formattedAmountTotal}</th>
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

    core.action_registry.add('deductions_report', DeductionsReport);

    return DeductionsReport;
});