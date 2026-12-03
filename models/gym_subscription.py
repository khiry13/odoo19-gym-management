from datetime import timedelta

from odoo import api, fields, models


class GymSubscription(models.Model):
    _name = "gym.subscription"
    _description = "Gym Subscription"
    _order = "start_date desc, id desc"

    member_id = fields.Many2one(
        "gym.member",
        string="Member",
        required=True,
        ondelete="restrict",
    )
    plan_id = fields.Many2one(
        "gym.plan",
        string="Source Plan",
        ondelete="set null",
        help="Live link to the plan this subscription was bought from. "
             "Used for reporting only; it never changes the frozen terms below.",
    )
    # Frozen copy of the plan terms at purchase time. Written once, never
    # recomputed from the plan, so editing the plan keeps old subscriptions intact.
    plan_name = fields.Char(string="Plan Name", readonly=True)
    session_count = fields.Integer(string="Sessions", readonly=True)
    duration_days = fields.Integer(string="Duration (Days)", readonly=True)
    price_paid = fields.Float(string="Price Paid", readonly=True)
    start_date = fields.Date(
        string="Start Date",
        required=True,
        default=fields.Date.context_today,
    )
    end_date = fields.Date(
        string="End Date",
        compute="_compute_end_date",
        store=True,
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("active", "Active"),
            ("expired", "Expired"),
            ("canceled", "Canceled"),
        ],
        string="State",
        required=True,
        default="draft",
    )

    @api.depends("start_date", "duration_days")
    def _compute_end_date(self):
        for sub in self:
            if sub.start_date and sub.duration_days:
                sub.end_date = sub.start_date + timedelta(days=sub.duration_days)
            else:
                sub.end_date = False

    @api.onchange("plan_id")
    def _onchange_plan_id(self):
        """Copy the plan terms into the frozen fields when a plan is picked."""
        if self.plan_id:
            self.plan_name = self.plan_id.name
            self.session_count = self.plan_id.session_count
            self.duration_days = self.plan_id.duration_days
            self.price_paid = self.plan_id.price

    @api.model_create_multi
    def create(self, vals_list):
        # Same frozen copy when a subscription is created without the form
        # (imports, RPC, code), where no onchange runs.
        for vals in vals_list:
            if vals.get("plan_id") and not vals.get("plan_name"):
                plan = self.env["gym.plan"].browse(vals["plan_id"])
                vals.setdefault("plan_name", plan.name)
                vals.setdefault("session_count", plan.session_count)
                vals.setdefault("duration_days", plan.duration_days)
                vals.setdefault("price_paid", plan.price)
        return super().create(vals_list)

    def action_confirm(self):
        self.write({"state": "active"})

    def action_cancel(self):
        self.write({"state": "canceled"})

    def action_reset_draft(self):
        self.write({"state": "draft"})

    @api.model
    def _cron_expire_subscriptions(self):
        today = fields.Date.context_today(self)
        expired = self.search([("state", "=", "active"), ("end_date", "<", today)])
        expired.write({"state": "expired"})
