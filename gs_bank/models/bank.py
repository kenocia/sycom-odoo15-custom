from odoo import _, api, fields, models, tools
from odoo.exceptions import AccessError, UserError, ValidationError
from datetime import date,datetime
from num2words import num2words
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN

class Bank(models.Model):
    _name = 'bank'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Bank'

    _rec_name = 'name'
    _order = 'name ASC'

    name = fields.Char(
        string='Name',
        required=True,
        default=lambda self: _('/'),
        copy=False
    )

    type_transaction = fields.Selection([
        ('debit', 'Debito'),
        ('credit', 'Credito'),
        ('transference', 'Transferencia'),
        ('deposit', 'Deposito'),
        ('check', 'Cheque'),

    ], string='Tipo de Transaccion', required=True,  tracking=True)
    
    state = fields.Selection(string='state', selection=[('draft', 'Borrador'), ('done', 'Validado'),('cancel', 'Anulado') ], default='draft', tracking=True)

    company_id = fields.Many2one(comodel_name='res.company', string='Compania', default=lambda self: self.env['res.company']._company_default_get('account.invoice') , required=True)
    journal_id = fields.Many2one(comodel_name='account.journal', string='Diario Contable', required=True)
    move_date = fields.Date(string='Fecha' , default=datetime.today(), required=True, tracking=True)
    total_amount = fields.Float(string='Total', required=True, tracking=True)
    desription = fields.Char(string='Descripcion', tracking=True)
    currency_id = fields.Many2one(comodel_name='res.currency', string='Moneda' , required=True, tracking=True)
    currency_rate = fields.Float(string='Tasa de Cambio', default=1.00 , required=True,digits=(12,4), tracking=True)
    move_id = fields.Many2one(comodel_name='account.move', string='Asiento Contable', copy=False)
    amount_in_words = fields.Char(string='Cantidad en Letras', copy=False, compute='_compute_amount_in_words')
    line_ids = fields.One2many(comodel_name='bank.transaction.line', inverse_name='movement_id', string='Transacciones', tracking=True)
    paid_to_id = fields.Many2one(comodel_name='res.partner', string='Pagar a', tracking=True)
    total_transaction = fields.Float(compute='_compute_total_transaction', string='Total Transaction')
    total_debit = fields.Float(compute='_compute_total_movs', string='Total Debito')
    total_credit = fields.Float(compute='_compute_total_movs', string='Total Credito')
    balance = fields.Float(compute='_compute_balance', string='Balance')

    sequence_generated = fields.Boolean(string="Sequence Generated", copy=False)
    
    # Compute methods

    @api.depends('total_amount')
    def _compute_amount_in_words(self):
        for rec in self:
            rec.amount_in_words = num2words(rec.total_amount, lang='es').upper()

    @api.depends('total_amount','total_transaction')
    def _compute_total_transaction(self):
        for rec in self:
            rec.total_transaction = rec.total_amount
    
    
    @api.depends('line_ids.amount' ,'total_credit','total_debit')
    def _compute_total_movs(self):
        for rec in self:
            rec.total_debit = sum(rec.line_ids.filtered(lambda x: x.type_move == 'debit').mapped('amount')) or 0.0
            rec.total_credit = sum(rec.line_ids.filtered(lambda x: x.type_move == 'credit').mapped('amount')) or 0.0


    @api.depends('balance', 'total_debit', 'total_credit', 'total_transaction')
    def _compute_balance(self):
        total_lines = 0
        for rec in self:
            total_lines = rec.total_debit - rec.total_credit
            # if rec.type_transaction == 'debit' or rec.type_transaction == 'transference' or rec.type_transaction == 'check':
            #     rec.balance = rec.total_transaction - rec.total_debit + rec.total_credit
            # else:
            #     rec.balance = rec.total_transaction - rec.total_debit - rec.total_credit
            rec.balance = rec.total_transaction - abs(total_lines)

    # Onchange methods

    @api.onchange('journal_id')
    def _onchange_journal_id(self):
        if self.journal_id:
            self.currency_id = self.journal_id.currency_id.id
            self.next_seq_name()

    @api.model
    def create(self, values):
        rec = super(Bank, self).create(values)
        rec.next_seq_name()
        return rec

    def next_seq_name(self):

        for move in self:

            if move.state == 'draft' and move.type_transaction == 'debit':
                sequence_id = move.journal_id.debit_sequence_id
                if sequence_id:
                    move.name = sequence_id.get_next_char(sequence_id.number_next_actual)
                else:
                    move.name = '/ - No Sequence Found'

            if move.state == 'draft' and move.type_transaction == 'credit':
                sequence_id = move.journal_id.credit_sequence_id
                if sequence_id:
                    move.name = sequence_id.get_next_char(sequence_id.number_next_actual)
                else:
                    move.name = '/ - No Sequence Found'

            if move.state == 'draft' and move.type_transaction == 'transference':
                sequence_id = move.journal_id.transference_sequence_id
                if sequence_id:
                    move.name = sequence_id.get_next_char(sequence_id.number_next_actual)
                else:
                    move.name = '/ - No Sequence Found'

            if move.state == 'draft' and move.type_transaction == 'deposit':
                sequence_id = move.journal_id.deposit_sequence_id
                if sequence_id:
                    move.name = sequence_id.get_next_char(sequence_id.number_next_actual)
                else:
                    move.name = '/ - No Sequence Found'

            if move.state == 'draft' and move.type_transaction == 'check':
                sequence_id = move.journal_id.cheq_sequence_id
                if sequence_id:
                    move.name = sequence_id.get_next_char(sequence_id.number_next_actual)
                else:
                    move.name = '/ - No Sequence Found'

    @api.onchange('move_date')
    def _onchange_move_date(self):
        # set the default currency rate
        if self.move_date and  self.currency_id != self.company_id.currency_id and self.currency_id.rate_ids:
            self.currency_rate = self.currency_id.rate_ids.filtered(lambda r: r.name <= self.move_date).sorted(lambda r: r.name)[-1].inverse_company_rate

    # pass type transaction to line to the context
    @api.onchange('type_transaction')
    def _onchange_type_transaction(self):
        if self.type_transaction:
            self.env.context = dict(self.env.context)
            self.env.context.update({'type_transaction': self.type_transaction})            

    # define the name of the sequence 
    def compute_name(self):
        for move in self:

            # confirm unique sequence
            search_id = move.env['bank'].search([('name','=',move.name)])

            if search_id and move.sequence_generated:
                raise ValidationError('Ya existe un movimiento con este nombre asignado %s.' %(search_id.name))

            if move.type_transaction == 'debit' and not move.journal_id.debit_sequence_id:
                raise ValidationError('Please define a sequence on your journal.')
            if move.type_transaction == 'credit' and not move.journal_id.credit_sequence_id:
                raise ValidationError('Please define a sequence on your journal.')
            if move.type_transaction == 'transference' and not move.journal_id.transference_sequence_id:
                raise ValidationError('Please define a sequence on your journal.')
            if move.type_transaction == 'deposit' and not move.journal_id.deposit_sequence_id:
                raise ValidationError('Please define a sequence on your journal.')
            if move.type_transaction == 'check' and not move.journal_id.cheq_sequence_id:
                raise ValidationError('Please define a sequence on your journal.')

            if not move.sequence_generated and move.state == 'draft':
                move.name = '/'

            if not move.sequence_generated and move.state != 'draft' and move.type_transaction == 'debit':
                sequence_id = move.journal_id.debit_sequence_id
                move.name = sequence_id.next_by_code(sequence_id.code)
                move.sequence_generated = True

            if not move.sequence_generated and move.state != 'draft' and move.type_transaction == 'credit':
                sequence_id = move.journal_id.credit_sequence_id
                move.name = sequence_id.next_by_code(sequence_id.code)
                move.sequence_generated = True

            if not move.sequence_generated and move.state != 'draft' and move.type_transaction == 'transference':
                sequence_id = move.journal_id.transference_sequence_id
                move.name = sequence_id.next_by_code(sequence_id.code)
                move.sequence_generated = True

            if not move.sequence_generated and move.state != 'draft' and move.type_transaction == 'deposit':
                sequence_id = move.journal_id.deposit_sequence_id
                move.name = sequence_id.next_by_code(sequence_id.code)
                move.sequence_generated = True

            if not move.sequence_generated and move.state != 'draft' and move.type_transaction == 'check':
                sequence_id = move.journal_id.cheq_sequence_id
                move.name = sequence_id.next_by_code(sequence_id.code)
                move.sequence_generated = True


    #Button Validate , generate the accounting move 
    def action_validate(self):

        # Check if there is an existing move for this transaction
        if not self.move_id:
            
            # If there is no move, create one
            move_id = self.env['account.move'].create({
                'date': self.move_date,
                'journal_id': self.journal_id.id,
                'ref': self.desription,
            })
            
        else:
            # If there is an existing move, use it and change its state to draft
            move_id = self.move_id
            # Delete all existing move lines
            move_id.line_ids.unlink()

        vals=[]
        amount = 0
        is_same_currency = True

        # Check if the transaction is in a different currency than the company's currency
        if self.currency_id != self.env.company.currency_id:
            # If it is, convert the total amount to the company's currency
            amount = self.total_amount * self.currency_rate
            is_same_currency = False
        else:
            amount = self.total_amount

        if move_id and self.line_ids:
            # Apunte que totaliza la transaccion
            # Add a line to the move that will total the transaction.

            if self.type_transaction == 'debit' or self.type_transaction == 'check' or self.type_transaction == 'transference':
                # If the transaction is a debit or check, use the journal's default credit account
                if len (self.journal_id.outbound_payment_method_line_ids.filtered(lambda x: x.payment_type == 'outbound').mapped('payment_account_id')) == 0:
                    raise UserError('Debe definir una cuenta de credito en el diario %s, en la configuración de pago.'%(self.journal_id.name))

                if not is_same_currency:
                    # If the transaction is in a different currency, add a line with the amount in the transaction currency
                    val = {
                        'company_id': self.company_id.id,
                        'account_id': self.journal_id.outbound_payment_method_line_ids.filtered(lambda x: x.payment_type == 'outbound').mapped('payment_account_id').id,
                        'credit':amount,
                        'name': self.desription,
                        'currency_movement_id': self.currency_id.id,
                        'amount_in_currency': self.total_amount,
                        'partner_id': self.paid_to_id.id or False,
                        'currency_id': self.currency_id.id,
                        'amount_currency': -1 * self.total_amount,
                    }
                else:
                    # If the transaction is in the same currency, add a line without the amount in the transaction currency
                    val = {
                        'company_id': self.company_id.id,
                        'account_id': self.journal_id.outbound_payment_method_line_ids.filtered(lambda x: x.payment_type == 'outbound').mapped('payment_account_id').id,
                        'credit':amount,
                        'name': self.desription,
                        'partner_id': self.paid_to_id.id or False
                    }                    
                vals.append((0,0,val))
            else :
                # If the transaction is not a debit or check, use the journal's profit account
                if len (self.journal_id.inbound_payment_method_line_ids.filtered(lambda x: x.payment_type == 'inbound').mapped('payment_account_id')) == 0:
                    raise UserError('Debe definir una cuenta de debito en el diario %s , en la configuración de pago.'%(self.journal_id.name))

                if not is_same_currency:
                    # If the transaction is in a different currency, add a line with the amount in the transaction currency
                    val = {
                        'company_id': self.company_id.id,
                        'account_id': self.journal_id.inbound_payment_method_line_ids.filtered(lambda x: x.payment_type == 'inbound').mapped('payment_account_id').id,
                        'debit': amount,
                        'name': self.desription,
                        'currency_movement_id': self.currency_id.id,
                        'amount_in_currency': self.total_amount,
                        'partner_id': self.paid_to_id.id or False,
                        'currency_id': self.currency_id.id,
                        'amount_currency': self.total_amount,
                    }
                else:
                    # If the transaction is in the same currency, add a line without the amount in the transaction currency
                    val = {
                        'company_id': self.company_id.id,
                        'account_id': self.journal_id.inbound_payment_method_line_ids.filtered(lambda x: x.payment_type == 'inbound').mapped('payment_account_id').id,
                        'debit': amount,
                        'name': self.desription,
                        'partner_id': self.paid_to_id.id or False
                    }
                vals.append((0,0,val))                
            
            for line in self.line_ids:

                if not is_same_currency:
                    amount = line.amount * self.currency_rate
                else:
                    amount = line.amount

                if line.type_move == 'debit':
                    val = {
                        'partner_id': line.partner_id.id,
                        'account_id': line.account_id.id,
                        'debit': amount,
                        'name': line.name,
                        # 'analytic_account_id': line.analityc_account_id.id,
                        # 'analytic_tag_ids': [(6, 0, line.analityc_tags_ids.ids)],
                        'currency_id': self.currency_id.id,
                        'amount_currency': line.amount,
                    }
                    vals.append((0,0,val))
                
                if line.type_move == 'credit':
                    val = {
                        'partner_id': line.partner_id.id,
                        'account_id': line.account_id.id,
                        'credit': amount,
                        'name': line.name,
                        # 'analytic_account_id': line.analityc_account_id.id,
                        # 'analytic_tag_ids': [(6, 0, line.analityc_tags_ids.ids)],
                        'currency_id': self.currency_id.id,
                        'amount_currency': -1 * line.amount,
                    }
                    vals.append((0,0,val))
        
        # Add the lines to the move
        move_id.line_ids = vals
        
        # Validate the move
        move_id.action_post()

        # # Update the transaction with the move
        self.move_id = move_id
        self.move_id.sudo().write({'name': self.name})

        # Update the transaction state
        self.state = 'done'

        # Update the transaction name
        if not self.sequence_generated:
            self.compute_name()
            self.move_id.sudo().write({'name': self.name})

    #Button Cancel
    def action_cancel(self):
        self.move_id.sudo().button_draft()
        self.move_id.sudo().button_cancel()
        self.state='cancel'
    
    #Button Set to Draft
    def action_set_to_draft(self):
        self.move_id.sudo().button_draft()
        self.state='draft'

    #Button print cheque 
    def action_print_check(self):
        return self.env.ref('gs_bank.action_report_template_cheque_voucher').report_action(self)        

    #Constraints methods

    #Restrict the deletion of a record if it is not in draft state
    def unlink(self):
        for rec in self:
            if rec.state != 'draft' or rec.sequence_generated:
                raise ValidationError('No puede borrar un registro bancario ya validado.')

            return super().unlink()

        # ------------------------------------------------------------------TO WORDS NUMBERS -------------------------------------------------------------------------------
    def decimal_a_letras(self, numero):
        for rec in self:
            numero_entero = int(numero)
            numero_decimal = int(Decimal(numero - numero_entero).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP) * 100)
            if numero_decimal < 10:
                numero_decimal = str(str('0') + str(numero_decimal))
            return str(str(num2words(numero_entero, lang='es')) + ' con ' + str(numero_decimal) + '/100')
    
    def to_word(self, number, mi_moneda):
        valor = number
        number = int(number)
        centavos = int((round(valor - number, 2)) * 100)
        UNIDADES = (
            '',
            'UN ',
            'DOS ',
            'TRES ',
            'CUATRO ',
            'CINCO ',
            'SEIS ',
            'SIETE ',
            'OCHO ',
            'NUEVE ',
            'DIEZ ',
            'ONCE ',
            'DOCE ',
            'TRECE ',
            'CATORCE ',
            'QUINCE ',
            'DIECISEIS ',
            'DIECISIETE ',
            'DIECIOCHO ',
            'DIECINUEVE ',
            'VEINTE '
        )

        DECENAS = (
            'VENTI',
            'TREINTA ',
            'CUARENTA ',
            'CINCUENTA ',
            'SESENTA ',
            'SETENTA ',
            'OCHENTA ',
            'NOVENTA ',
            'CIEN ')

        CENTENAS = (
            'CIENTO ',
            'DOSCIENTOS ',
            'TRESCIENTOS ',
            'CUATROCIENTOS ',
            'QUINIENTOS ',
            'SEISCIENTOS ',
            'SETECIENTOS ',
            'OCHOCIENTOS ',
            'NOVECIENTOS '
        )
        MONEDAS = (
            {'country': u'Colombia', 'currency': 'COP', 'singular': u'PESO COLOMBIANO',
             'plural': u'PESOS COLOMBIANOS',
             'symbol': u'$'},
            {'country': u'Honduras', 'currency': 'HNL', 'singular': u'Lempira', 'plural': u'Lempiras',
             'symbol': u'L'},
            {'country': u'Estados Unidos', 'currency': 'USD', 'singular': u'DÓLAR', 'plural': u'DÓLARES',
             'symbol': u'US$'},
            {'country': u'Europa', 'currency': 'EUR', 'singular': u'EURO', 'plural': u'EUROS', 'symbol': u'€'},
            {'country': u'México', 'currency': 'MXN', 'singular': u'PESO MEXICANO', 'plural': u'PESOS MEXICANOS',
             'symbol': u'$'},
            {'country': u'Perú', 'currency': 'PEN', 'singular': u'NUEVO SOL', 'plural': u'NUEVOS SOLES',
             'symbol': u'S/.'},
            {'country': u'Reino Unido', 'currency': 'GBP', 'singular': u'LIBRA', 'plural': u'LIBRAS',
             'symbol': u'£'}
        )
        if mi_moneda != None:

            for r in MONEDAS:
                if r['currency'] == mi_moneda:
                    moneda = r

            # moneda = filter(lambda x: x['currency'] == mi_moneda, MONEDAS).next()
            if number < 2:
                moneda = moneda['singular']
            else:
                moneda = moneda['plural']

        else:
            moneda = ""
        converted = ''
        if not (0 < number < 999999999):
            return 'No es posible convertir el numero a letras'

        number_str = str(number).zfill(9)
        millones = number_str[:3]
        miles = number_str[3:6]
        cientos = number_str[6:]

        if (millones):
            if (millones == '001'):
                converted += 'UN MILLON '
            elif (int(millones) > 0):
                converted += '%sMILLONES ' % self.convert_group(millones)

        if (miles):
            if (miles == '001'):
                converted += 'MIL '
            elif (int(miles) > 0):
                converted += '%sMIL ' % self.convert_group(miles)

        if (cientos):
            if (cientos == '001'):
                converted += 'UN '
            elif (int(cientos) > 0):
                converted += '%s ' % self.convert_group(cientos)
        if (centavos) > 0:
            converted += "con %2i/100 " % centavos
        converted += moneda
        return converted.title()

    def convert_group(self, n):
        UNIDADES = (
            '',
            'UN ',
            'DOS ',
            'TRES ',
            'CUATRO ',
            'CINCO ',
            'SEIS ',
            'SIETE ',
            'OCHO ',
            'NUEVE ',
            'DIEZ ',
            'ONCE ',
            'DOCE ',
            'TRECE ',
            'CATORCE ',
            'QUINCE ',
            'DIECISEIS ',
            'DIECISIETE ',
            'DIECIOCHO ',
            'DIECINUEVE ',
            'VEINTE '
        )
        DECENAS = (
            'VEINTI',
            'TREINTA ',
            'CUARENTA ',
            'CINCUENTA ',
            'SESENTA ',
            'SETENTA ',
            'OCHENTA ',
            'NOVENTA ',
            'CIEN '
        )

        CENTENAS = (
            'CIENTO ',
            'DOSCIENTOS ',
            'TRESCIENTOS ',
            'CUATROCIENTOS ',
            'QUINIENTOS ',
            'SEISCIENTOS ',
            'SETECIENTOS ',
            'OCHOCIENTOS ',
            'NOVECIENTOS '
        )
        MONEDAS = (
            {'country': u'Colombia', 'currency': 'COP', 'singular': u'PESO COLOMBIANO',
             'plural': u'PESOS COLOMBIANOS',
             'symbol': u'$'},
            {'country': u'Honduras', 'currency': 'HNL', 'singular': u'Lempira', 'plural': u'Lempiras',
             'symbol': u'L'},
            {'country': u'Estados Unidos', 'currency': 'USD', 'singular': u'DÓLAR', 'plural': u'DÓLARES',
             'symbol': u'US$'},
            {'country': u'Europa', 'currency': 'EUR', 'singular': u'EURO', 'plural': u'EUROS', 'symbol': u'€'},
            {'country': u'México', 'currency': 'MXN', 'singular': u'PESO MEXICANO', 'plural': u'PESOS MEXICANOS',
             'symbol': u'$'},
            {'country': u'Perú', 'currency': 'PEN', 'singular': u'NUEVO SOL', 'plural': u'NUEVOS SOLES',
             'symbol': u'S/.'},
            {'country': u'Reino Unido', 'currency': 'GBP', 'singular': u'LIBRA', 'plural': u'LIBRAS',
             'symbol': u'£'}
        )
        output = ''

        if (n == '100'):
            output = "CIEN "
        elif (n[0] != '0'):
            output = CENTENAS[int(n[0]) - 1]

        k = int(n[1:])
        if (k <= 20):
            output += UNIDADES[k]
        else:
            if ((k > 30) & (n[2] != '0')):
                output += '%sY %s' % (DECENAS[int(n[1]) - 2], UNIDADES[int(n[2])])
            else:
                output += '%s%s' % (DECENAS[int(n[1]) - 2], UNIDADES[int(n[2])])

        return output

    def addComa(self, snum):
        s = snum;
        i = s.index('.')  # Se busca la posición del punto decimal
        while i > 3:
            i = i - 3
            s = s[:i] + ',' + s[i:]
        return s

# Model to store the lines of the bank transaction
class BankTransactionLine(models.Model):
    _name = 'bank.transaction.line'
    _description = 'BankTransactionLine'

    _rec_name = 'name'
    _order = 'name ASC'

    name = fields.Char(
        string='Description',
        required=True,
        default=lambda self: _('New'),
        copy=False
    )

    movement_id = fields.Many2one(comodel_name='bank', string='')
    account_id = fields.Many2one(comodel_name='account.account', string='Cuenta')
    partner_id = fields.Many2one(comodel_name='res.partner', string='Empresa')
    analityc_account_id = fields.Many2one(comodel_name='account.analytic.account', string='Cuenta Analitica')
    # analityc_tags_ids = fields.Many2many(comodel_name='account.analytic.tag', string='Etiqueta Analitica')
    type_move = fields.Selection(string='Debito/Credito', selection=[('debit', 'Debito'), ('credit', 'Credito')], required=True)
    amount = fields.Float(string='Importe')
    parent_type_transaction = fields.Selection(related='movement_id.type_transaction', string='Tipo de Transaccion Padre', store=False)


    # Should be called when the user changes the type of transaction
    @api.onchange('parent_type_transaction')
    def _onchange_parent_type_transaction(self):
        if self.parent_type_transaction == 'debit' or self.parent_type_transaction == 'check' or self.parent_type_transaction == 'transference':
            self.type_move = 'debit'
        else:
            self.type_move = 'credit'
        