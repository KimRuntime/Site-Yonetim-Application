"""
Name(s) Surname(s) : Ayhan Yakan, Mustafa Ege Türker, Nazife Kaya
Student No(s)#     : 241805017, 241805034, 241805082
General Comments   : Monthly billing preview, confirmation and period totals (US14, US19).
"""
from dataclasses import dataclass
from decimal import Decimal

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Exists, OuterRef

from .models import DuesCharge, Residency, Unit, active_q, today


@dataclass(frozen=True)
class PeriodSummary:
    charged: Decimal
    collected: Decimal

    @property
    def outstanding(self):
        return self.charged - self.collected


def _receipts(charge):
    return sum((payment.amount for payment in charge.payments.all()), Decimal("0.00"))


def overdue_count(site, on):
    charges = DuesCharge.objects.filter(unit__block__site=site, due_date__lt=on).prefetch_related("payments")
    return sum(charge.amount > _receipts(charge) for charge in charges)


def period_summary(site, period):
    # Sum each invoice once, even if it has multiple receipts. Use exact Decimal arithmetic on SQLite.
    charges = DuesCharge.objects.filter(unit__block__site=site, billing_period=period).prefetch_related("payments")
    charged = collected = Decimal("0.00")
    for charge in charges:
        charged += charge.amount
        collected += _receipts(charge)
    return PeriodSummary(charged, collected)


@dataclass
class ChargePlan:
    create: list
    skip: list
    excluded: int

    def signature(self):
        return [[u.pk for u in self.create], [u.pk for u in self.skip], self.excluded]


def preview(site, billing_period, include_vacant, on):
    active = Residency.objects.filter(active_q(on), unit_id=OuterRef("pk"))
    existing = DuesCharge.objects.filter(unit_id=OuterRef("pk"), billing_period=billing_period)
    units = (Unit.objects.filter(block__site=site).select_related("block")
             .annotate(occupied=Exists(active), billed=Exists(existing))
             .order_by("block__block_label", "unit_number"))
    plan = ChargePlan([], [], 0)
    for unit in units:
        if not include_vacant and not unit.occupied:
            plan.excluded += 1
        elif unit.billed:
            plan.skip.append(unit)
        else:
            plan.create.append(unit)
    return plan


class StalePreview(Exception):
    """The manager needs to see a fresh preview before committing this batch."""


@transaction.atomic
def confirm(actor, site, values, expected):
    on = today()
    if not actor.manages(site, on):
        raise PermissionDenied
    plan = preview(site, values["billing_period"], values["include_vacant"], on)
    if plan.signature() != expected:
        raise StalePreview
    # Form supplies validated positive cents and first-of-month dates. BR09 is also a DB constraint.
    DuesCharge.objects.bulk_create([
        DuesCharge(unit=unit, billing_period=values["billing_period"],
                   amount=values["amount"], due_date=values["due_date"])
        for unit in plan.create
    ])
    return plan
