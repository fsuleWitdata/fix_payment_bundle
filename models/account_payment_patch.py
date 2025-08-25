# models/account_payment_patch.py
from odoo import api, models

class AccountPayment(models.Model):
    _inherit = "account.payment"

    def _is_advance_bundle(self):
        self.ensure_one()
        return bool(self.is_main_payment) and not (
            self.invoice_ids or self.reconciled_invoice_ids or self.reconciled_bill_ids
        )

    @api.depends('is_main_payment',
                 'link_payment_ids.state',
                 'invoice_ids', 'reconciled_invoice_ids', 'reconciled_bill_ids')
    def _compute_state(self):
        # 1) que corra la lógica base (incluye regla estándar de Odoo)
        super()._compute_state()

        # 2) si es bundle anticipo y todos los hijos están posted/reconciled => marcar Pagado
        for rec in self.filtered('is_main_payment'):
            try:
                if rec._is_advance_bundle():
                    links_all_ok = all(l.state in ('posted', 'reconciled') for l in rec.link_payment_ids)
                    if links_all_ok:
                        rec.state = 'reconciled'   # Pagado
            except Exception:
                continue
