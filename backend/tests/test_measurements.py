from decimal import Decimal, localcontext
from typing import ClassVar

import pytest
from django.db import connection, models
from django.test.utils import isolate_apps

from shared_kernel.measurements import (
    FractionalCountError,
    Measurement,
    Provenance,
    Quantity,
    Unit,
    UnsupportedUnitError,
    canonical_unit,
)


def test_resolves_only_units_that_store_as_is():
    assert canonical_unit("kg") is Unit.KILOGRAM
    assert canonical_unit("m") is Unit.METER
    assert canonical_unit("°") is Unit.DEGREE
    with pytest.raises(UnsupportedUnitError, match="not a canonical storage unit"):
        canonical_unit("lb")
    with pytest.raises(UnsupportedUnitError, match="Unsupported unit"):
        canonical_unit("stone")


@pytest.mark.parametrize(
    ("amount", "source", "canonical", "expected"),
    [
        ("150.125", "lb", Unit.KILOGRAM, "68.095555"),
        ("2.345", "min", Unit.SECOND, "140.700000"),
        ("123.456", "kJ", Unit.KILOCALORIE, "29.506692"),
        ("20", "mm", Unit.MILLIMETER, "20.000000"),
    ],
)
def test_normalizes_and_converts_back(amount, source, canonical, expected):
    quantity = Quantity.from_value(amount, source, decimal_places=6)

    assert quantity.unit is canonical
    assert quantity.value.as_tuple() == Decimal(expected).as_tuple()
    assert abs(quantity.to(source, decimal_places=3) - Decimal(amount)) <= Decimal("0.001")


def test_converts_between_millimeters_and_meters():
    depth = Quantity.from_value(10, "mm", canonical_unit="m", decimal_places=6)

    assert depth == Quantity(Decimal("0.01"), Unit.METER)
    assert depth.to("mm", decimal_places=0) == 10


def test_uses_field_precision_and_rounds_ties_to_even():
    with localcontext() as context:
        context.prec = 2
        lower = Quantity.from_value("6.276", "kJ", decimal_places=0)
        upper = Quantity.from_value("10.460", "kJ", decimal_places=0)
        food_mass = Quantity.from_value(
            "0.12525", "kg", canonical_unit="g", decimal_places=1
        )

    assert lower.value == upper.value == Decimal(2)
    assert food_mass == Quantity(Decimal("125.2"), Unit.GRAM)
    assert food_mass.to("kg", decimal_places=5) == Decimal("0.12520")


@pytest.mark.parametrize("unit", ["stone", "s"])
def test_rejects_unsupported_or_incompatible_units(unit):
    mass = Quantity.from_value(12, "lb", decimal_places=6)

    with pytest.raises(UnsupportedUnitError, match=unit):
        mass.to(unit, decimal_places=3)
    with pytest.raises(UnsupportedUnitError, match=unit):
        Quantity.from_value(12, unit, canonical_unit="kg", decimal_places=6)


@pytest.mark.parametrize("amount", ["NaN", "Infinity", "not a number", 1.2, True])
def test_rejects_invalid_amounts(amount):
    with pytest.raises(ValueError, match="Quantity input"):
        Quantity.from_value(amount, "kg", decimal_places=3)


def test_repetitions_are_whole_and_scale_points_allow_fractions():
    repetitions = Quantity.from_value(15, "reps", decimal_places=3)
    points = Quantity.from_value("3.5", "points", decimal_places=3)

    assert repetitions == Quantity(Decimal("15.000"), Unit.REPETITION)
    assert points == Quantity(Decimal("3.500"), Unit.POINT)
    with pytest.raises(FractionalCountError, match="whole number"):
        Quantity.from_value("10.5", "reps", decimal_places=3)
    with pytest.raises(FractionalCountError, match="whole number"):
        Quantity(Decimal("0.500"), Unit.REPETITION)


def test_provenance_contract():
    assert {kind.value for kind in Provenance} == {
        "self_reported",
        "measured",
        "estimated",
        "imported",
        "calculated",
        "ai_inferred",
        "unknown",
    }


@pytest.mark.django_db(transaction=True)
@isolate_apps()
def test_persists_unknown_as_null_and_preserves_known_zero():
    class MeasurementRow(models.Model):
        value = models.DecimalField(max_digits=12, decimal_places=6, null=True)
        provenance = models.CharField(
            max_length=13, choices=[(kind.value, kind.name) for kind in Provenance]
        )
        objects: ClassVar[models.Manager["MeasurementRow"]] = models.Manager()

        class Meta:
            app_label = "shared_kernel"

    with connection.schema_editor() as editor:
        editor.create_model(MeasurementRow)
    try:
        missing = Measurement(None, Provenance.ESTIMATED)
        zero = Measurement(Quantity.from_value(0, "lb", decimal_places=6), Provenance.MEASURED)
        weight = Measurement(Quantity.from_value(2, "lb", decimal_places=6))
        missing_row = MeasurementRow.objects.create(**missing.as_storage())
        zero_row = MeasurementRow.objects.create(**zero.as_storage())
        weight_row = MeasurementRow.objects.create(**weight.as_storage())

        assert MeasurementRow.objects.filter(pk=missing_row.pk, value__isnull=True).exists()
        missing_row.refresh_from_db()
        zero_row.refresh_from_db()
        weight_row.refresh_from_db()
        assert (missing_row.value, missing_row.provenance) == (None, "unknown")
        assert (zero_row.value, zero_row.provenance) == (Decimal(0), "measured")
        assert (weight_row.value, weight_row.provenance) == (Decimal("0.907185"), "unknown")
    finally:
        with connection.schema_editor() as editor:
            editor.delete_model(MeasurementRow)
