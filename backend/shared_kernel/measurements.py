from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from fractions import Fraction
from typing import Self, TypedDict


class Unit(StrEnum):
    KILOGRAM = "kg"
    GRAM = "g"
    POUND = "lb"
    SECOND = "s"
    MINUTE = "min"
    KILOCALORIE = "kcal"
    KILOJOULE = "kJ"
    METER = "m"
    MILLIMETER = "mm"
    MILLILITER = "mL"
    NEWTON = "N"
    DEGREE = "°"
    BEATS_PER_MINUTE = "latidos/min"
    REPETITION = "reps"
    POINT = "points"


class UnsupportedUnitError(ValueError):
    """The unit is unknown, incompatible, or unavailable for storage."""


class FractionalCountError(ValueError):
    """A count is not a whole number."""


# Each entry gives the base unit of the magnitude and the factor to convert to it.
_UNIT_CONVERSIONS: dict[Unit, tuple[Unit, Fraction]] = {
    Unit.KILOGRAM: (Unit.KILOGRAM, Fraction(1)),
    Unit.GRAM: (Unit.KILOGRAM, Fraction(1, 1000)),
    Unit.POUND: (Unit.KILOGRAM, Fraction("0.45359237")),
    Unit.SECOND: (Unit.SECOND, Fraction(1)),
    Unit.MINUTE: (Unit.SECOND, Fraction(60)),
    Unit.KILOCALORIE: (Unit.KILOCALORIE, Fraction(1)),
    Unit.KILOJOULE: (Unit.KILOCALORIE, Fraction(1) / Fraction("4.184")),
    Unit.METER: (Unit.METER, Fraction(1)),
    Unit.MILLIMETER: (Unit.METER, Fraction(1, 1000)),
    Unit.MILLILITER: (Unit.MILLILITER, Fraction(1)),
    Unit.NEWTON: (Unit.NEWTON, Fraction(1)),
    Unit.DEGREE: (Unit.DEGREE, Fraction(1)),
    Unit.BEATS_PER_MINUTE: (Unit.BEATS_PER_MINUTE, Fraction(1)),
    Unit.REPETITION: (Unit.REPETITION, Fraction(1)),
    Unit.POINT: (Unit.POINT, Fraction(1)),
}
_CANONICAL_UNITS = {unit for unit, _ in _UNIT_CONVERSIONS.values()} | {Unit.GRAM, Unit.MILLIMETER}
# Units that stay as entered, instead of in their base unit, unless a field says otherwise.
_DEFAULT_CANONICAL_UNITS = {Unit.MILLIMETER: Unit.MILLIMETER}


def _resolve_unit(unit: str) -> Unit:
    try:
        return Unit(unit)
    except ValueError as exc:
        raise UnsupportedUnitError(f"Unsupported unit: {unit!r}") from exc


def _canonical_unit(unit: str) -> Unit:
    resolved = _resolve_unit(unit)
    if resolved not in _CANONICAL_UNITS:
        raise UnsupportedUnitError(f"Unit {unit!r} is not a canonical storage unit")
    return resolved


def canonical_unit(unit: str) -> Unit:
    """Resolve a unit that stores as-is, such as kg, s or m."""
    return _canonical_unit(unit)


def _convert(value: Decimal, source: Unit, target: Unit, decimal_places: int) -> Decimal:
    source_base, source_factor = _UNIT_CONVERSIONS[source]
    target_base, target_factor = _UNIT_CONVERSIONS[target]
    if source_base != target_base:
        raise UnsupportedUnitError(f"Cannot convert {source!r} to {target!r}")
    if type(decimal_places) is not int or decimal_places < 0:
        raise ValueError("decimal_places must be a non-negative integer")

    # Exact factors let us round once, including ties in conversions involving kJ.
    scaled = round(Fraction(value) * source_factor / target_factor * 10**decimal_places)
    sign, digits, _ = Decimal(scaled).as_tuple()
    return Decimal((sign, digits, -decimal_places))


@dataclass(frozen=True, slots=True)
class Quantity:
    """A finite decimal amount expressed in its canonical storage unit."""

    value: Decimal
    unit: Unit

    def __post_init__(self) -> None:
        object.__setattr__(self, "unit", _canonical_unit(self.unit))
        if not isinstance(self.value, Decimal) or not self.value.is_finite():
            raise ValueError("Quantity value must be a finite Decimal")
        if self.unit is Unit.REPETITION and self.value != self.value.to_integral_value():
            raise FractionalCountError("Repetitions must be a whole number")

    @classmethod
    def from_value(
        cls,
        value: Decimal | int | str,
        unit: str,
        *,
        decimal_places: int,
        canonical_unit: str | None = None,
    ) -> Self:
        """Normalize an input at the storage precision defined by its field."""
        source = _resolve_unit(unit)
        target = (
            _DEFAULT_CANONICAL_UNITS.get(source, _UNIT_CONVERSIONS[source][0])
            if canonical_unit is None
            else _canonical_unit(canonical_unit)
        )
        if isinstance(value, bool) or not isinstance(value, (Decimal, int, str)):
            raise ValueError("Quantity input must be a Decimal, integer, or decimal string")
        try:
            amount = Decimal(value)
        except InvalidOperation as exc:
            raise ValueError("Quantity input must be a finite decimal number") from exc
        if not amount.is_finite():
            raise ValueError("Quantity input must be a finite decimal number")
        return cls(_convert(amount, source, target, decimal_places), target)

    def to(self, unit: str, *, decimal_places: int) -> Decimal:
        """Convert the stored amount at the requested presentation precision."""
        return _convert(self.value, self.unit, _resolve_unit(unit), decimal_places)


class Provenance(StrEnum):
    SELF_REPORTED = "self_reported"
    MEASURED = "measured"
    ESTIMATED = "estimated"
    IMPORTED = "imported"
    CALCULATED = "calculated"
    AI_INFERRED = "ai_inferred"
    UNKNOWN = "unknown"


class _MeasurementStorage(TypedDict):
    value: Decimal | None
    provenance: str


@dataclass(frozen=True, slots=True)
class Measurement:
    """A quantity and its provenance, or an absent value with unknown provenance."""

    quantity: Quantity | None
    provenance: Provenance = Provenance.UNKNOWN

    def __post_init__(self) -> None:
        provenance = Provenance(self.provenance)
        if self.quantity is None:
            provenance = Provenance.UNKNOWN
        object.__setattr__(self, "provenance", provenance)

    def as_storage(self) -> _MeasurementStorage:
        """Return the values for a nullable decimal field and a provenance field."""
        return {
            "value": self.quantity.value if self.quantity is not None else None,
            "provenance": self.provenance.value,
        }
