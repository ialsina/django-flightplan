from __future__ import annotations

from django.core.exceptions import ValidationError
from django.db import models


class IcaoItemModel(models.Model):
    """Abstract base for ICAO flight plan filing items (Doc 4444)."""

    icao_item_number: int = 0
    icao_item_title: str = ""

    class Meta:
        abstract = True

    @classmethod
    def filing_field_names(cls) -> tuple[str, ...]:
        """Field names required when the parent plan is not in DRAFT status."""
        return ()

    def clean(self) -> None:
        super().clean()
        # An assigned but unsaved plan has no id yet, as on the admin "add" page.
        if self.flight_plan_id is None and not self._meta.get_field("flight_plan").is_cached(self):
            raise ValidationError({"flight_plan": "Flight plan is required."})
        self.clean_icao_item()

    def clean_icao_item(self) -> None:
        """Subclass hook for item-specific validation."""
