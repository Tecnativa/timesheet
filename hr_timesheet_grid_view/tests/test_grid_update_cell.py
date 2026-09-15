# Copyright 2026 Tecnativa - Juan Carlos Oñate
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html)
from odoo import fields

from odoo.addons.base.tests.common import BaseCommon


class TestGridUpdateCell(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.lines = cls.env["account.analytic.line"]
        cls.employee = cls.env["hr.employee"].create({"name": "Grid test employee"})
        cls.project = cls.env["project.project"].create(
            {"name": "Grid test project", "allow_timesheets": True}
        )
        cls.today = fields.Date.today()
        cls.domain = [
            ("project_id", "=", cls.project.id),
            ("employee_id", "=", cls.employee.id),
            ("date", "=", cls.today),
        ]

    def _line(self, name, hours):
        return self.lines.create(
            {
                "name": name,
                "project_id": self.project.id,
                "employee_id": self.employee.id,
                "date": self.today,
                "unit_amount": hours,
            }
        )

    def test_update_single_existing_line(self):
        line = self._line("Existing", 2)
        self.lines.grid_update_cell(self.domain, "unit_amount", 1.5)
        self.assertEqual(line.unit_amount, 3.5)
        self.assertEqual(self.lines.search_count(self.domain), 1)

    def test_create_adjustment_line_when_none_exists(self):
        self.lines.grid_update_cell(self.domain, "unit_amount", 4)
        line = self.lines.search(self.domain)
        self.assertEqual(line.name, "Timesheet Adjustment")
        self.assertEqual(line.unit_amount, 4)

    def test_create_adjustment_line_when_several_exist(self):
        self._line("First", 2)
        self._line("Second", 3)
        self.lines.grid_update_cell(self.domain, "unit_amount", 1)
        lines = self.lines.search(self.domain)
        self.assertEqual(len(lines), 3)
        adjustment = lines.filtered(lambda x: x.name == "Timesheet Adjustment")
        self.assertEqual(adjustment.unit_amount, 1)
