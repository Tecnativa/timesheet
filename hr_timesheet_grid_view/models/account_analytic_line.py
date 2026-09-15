# Copyright 2026 Tecnativa - Juan Carlos Oñate
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html)
from odoo import fields, models


class AccountAnalyticLine(models.Model):
    _inherit = "account.analytic.line"

    def grid_update_cell(self, domain, measure, delta):
        """A cell with a single line gets the delta applied on it; otherwise
        an adjustment line is created with the row and column values."""
        lines = self.search(domain)
        if len(lines) == 1 and not lines.readonly_timesheet:
            lines.write({measure: lines[measure] + delta})
            return True
        values = {"name": self.env._("Timesheet Adjustment"), measure: delta}
        for item in domain:
            if isinstance(item, (list, tuple)) and len(item) == 3:
                field, operator, value = item
                if operator == "=" and field in self._fields:
                    values[field] = value
                elif field == "date" and operator == ">=":
                    values["date"] = fields.Date.to_date(value)
        self.create(values)
        return True
