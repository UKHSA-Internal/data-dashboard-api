from collections.abc import Collection
from itertools import starmap

from django.core.exceptions import ValidationError
from django.db import models
from wagtail.admin.forms import WagtailAdminPageForm
from wagtail.admin.panels import FieldPanel, mark_safe

from cms.auth_content.auth_utils import (
    _create_required_form_field,
    _wildcard_chain_valid,
)
from cms.auth_content.constants import PERMISSION_SET_FIELDS
from cms.dynamic_content import help_texts
from cms.metrics_interface.field_choices_callables import (
    get_all_geography_names_and_codes,
    get_all_geography_type_names_and_ids,
    get_all_metric_names_and_ids,
    get_all_sub_theme_names_and_ids,
    get_all_theme_names_and_ids,
    get_all_topic_names_and_ids,
)
from common.auth.permissions import WILDCARD_ID_VALUE

DUPLICATE_DISPLAY_NAME_CODE = "duplicate_display_name"

PERMISSION_FIELDS = (
    "theme",
    "sub_theme",
    "topic",
    "metric",
    "geography_type",
    "geography",
)

DUPLICATE_PERMISSIONS_MESSAGE = (
    "A permission set comprising the same unique permissions combination "
    "already exists called “%(permission_set_name)s”. "
    "Permission sets must represent a unique combination of permissions."
)

DUPLICATE_NAME_MESSAGE = (
    "A permission set with the name “%(permission_set_name)s” already exists. "
    "Permission sets must have unique names."
)


class PermissionSetForm(WagtailAdminPageForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in PERMISSION_SET_FIELDS:
            self.fields[field["field_name"]] = _create_required_form_field(
                field, WILDCARD_ID_VALUE, help_texts.PERMISSION_SET_FIELD_REQUIRED
            )

        if (self.instance and self.instance.pk) or getattr(self, "is_bound", False):
            self._initialize_dependent_fields()

    def _initialize_dependent_fields(self):
        """Initialize choices for cascading dependent fields"""
        dependent_fields = {
            "sub_theme": ("Select theme first", "* (All sub-themes)"),
            "topic": ("Select sub-theme first", "* (All topics)"),
            "metric": ("Select topic first", "* (All metrics)"),
            "geography": ("Select geography type first", "* (All geographies)"),
        }

        for field_name, (placeholder, wildcard_label) in dependent_fields.items():
            value = self._get_dependent_field_value(field_name)
            if value:
                choices = self._get_field_choices(value, placeholder, wildcard_label)
                self.fields[field_name].widget.choices = choices

    def _get_dependent_field_value(self, field_name: str):
        if getattr(self, "is_bound", False):
            return self.data.get(field_name)

        return getattr(self.instance, field_name, None)

    @staticmethod
    def _get_field_choices(value, placeholder, wildcard_label):
        """Generate choices list based on field value"""
        if value == WILDCARD_ID_VALUE:
            return [(WILDCARD_ID_VALUE, wildcard_label)]
        return [("", placeholder), (value, f"Loading... (ID: {value})")]

    class Media:
        js = ["js/permission_set.js"]

    def clean(self):
        """Summarise missing required fields for the CMS error message."""
        cleaned_data = super().clean()

        if any(self.has_error(field, code="required") for field in PERMISSION_FIELDS):
            required_fields_message = "Please complete the required permission fields."
            raise ValidationError(required_fields_message)

        return cleaned_data


class PermissionSet(models.Model):
    name = models.CharField(
        max_length=500,
        blank=True,
        editable=False,
        help_text="Auto-generated display name",
    )
    display_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text=help_texts.PERMISSION_SET_DISPLAY_NAME,
    )
    theme = models.CharField(max_length=255, blank=False, default="")
    sub_theme = models.CharField(max_length=255, blank=False, default="")
    topic = models.CharField(max_length=255, blank=False, default="")
    metric = models.CharField(max_length=255, blank=False, default="")
    geography_type = models.CharField(max_length=255, blank=False, default="")
    geography = models.CharField(max_length=255, blank=False, default="")

    base_form_class = PermissionSetForm

    @property
    def permission_set_details(self):
        parts = [part.strip() for part in self.name.split("|")]
        return mark_safe("<br>".join(parts))

    @property
    def global_access(self):
        return (
            self.theme == WILDCARD_ID_VALUE and self.geography_type == WILDCARD_ID_VALUE
        )

    panels = [
        FieldPanel("display_name"),
        FieldPanel("theme"),
        FieldPanel("sub_theme"),
        FieldPanel("topic"),
        FieldPanel("metric"),
        FieldPanel("geography_type"),
        FieldPanel("geography"),
    ]

    def field_combination_valid(self) -> bool:
        """
        Validate the selected permission fields against the wildcard hierarchy rules.

        Checks that the theme, sub-theme, topic and metric fields form a valid
        hierarchy, and that the geography type and geography fields follow
        the existing wildcard rules.

        Note:
            All fields are now required, but existing permission sets may still have
            empty ones. Treat those as invalid before checking the wildcard hierarchy.

        Returns:
            True if all fields contain a value and both permission hierarchies are valid, otherwise False.
        """
        metric_attributes = (self.theme, self.sub_theme, self.topic, self.metric)
        geography_attributes = (self.geography_type, self.geography)

        if not (all(metric_attributes) and all(geography_attributes)):
            return False

        return _wildcard_chain_valid(*metric_attributes) and _wildcard_chain_valid(
            *geography_attributes
        )

    def clean(self) -> None:
        """
        Validate permission field combinations during model validation.

        Ensures the selected permissions follow the existing wildcard
        hierarchy rules before proceeding with Django's standard
        model validation.

        Raises:
            ValidationError: If the selected permission fields form
                an invalid combination.
        """
        if not self.field_combination_valid():
            invalid_permission_set_message = "Invalid permission set"
            raise ValidationError(invalid_permission_set_message)
        return super().clean()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "theme",
                    "sub_theme",
                    "topic",
                    "metric",
                    "geography_type",
                    "geography",
                ],
                name="unique_permission_set",
            ),
            models.UniqueConstraint(
                fields=["display_name"],
                condition=models.Q(display_name__isnull=False),
                name="unique_non_null_display_name",
                violation_error_code=DUPLICATE_DISPLAY_NAME_CODE,
                violation_error_message=(
                    "A permission set with this name already exists. "
                    "Permission sets must have unique names."
                ),
            ),
        ]

    def validate_constraints(self, exclude: Collection[str] | None = None) -> None:
        """
        Validate model constraints and enhance duplicate permission set errors.

        Uses Django's standard constraint validation to preserve the existing
        uniqueness rules. When validation fails, recognised duplicate errors
        are updated to include the name of the conflicting permission set.

        Unrelated validation errors are preserved without modification.

        Args:
            exclude: Optional collection of field names to exclude
                from constraint validation.

        Raises:
            ValidationError: If one or more model constraints are violated.
        """
        try:
            super().validate_constraints(exclude=exclude)
        except ValidationError as exc:
            if not hasattr(exc, "error_dict"):
                raise

            enriched = {
                field: [self._with_existing_set_name(error) for error in errors]
                for field, errors in exc.error_dict.items()
            }

            raise ValidationError(enriched) from exc

    def _with_existing_set_name(self, error: ValidationError) -> ValidationError:
        """
        Enhance recognised duplicate errors with the existing permission set name.

        Identifies whether the error relates to a duplicate permission
        combination or a duplicate display name, then delegates to the
        existing permission set lookup.

        Errors unrelated to these two uniqueness constraints are returned
        unchanged.

        Args:
            error: The original Django constraint validation error.

        Returns:
            The enhanced validation error containing the existing
            permission set name, or the original error if unrecognised
            or if no matching record is found.
        """
        if error.code == "unique_together":
            return self._error_naming_existing_set(
                error,
                PERMISSION_FIELDS,
                DUPLICATE_PERMISSIONS_MESSAGE,
            )

        if error.code == DUPLICATE_DISPLAY_NAME_CODE:
            return self._error_naming_existing_set(
                error,
                ("display_name",),
                DUPLICATE_NAME_MESSAGE,
            )

        return error

    def _error_naming_existing_set(
        self,
        error: ValidationError,
        fields: tuple[str, ...],
        message: str,
    ) -> ValidationError:
        """
        Include the existing permission set's name in a validation error.

        Searches for an existing permission set matching the supplied fields.
        When validating an existing record, the current record is excluded
        to prevent it from matching itself.

        Uses the existing permission set's display name where available,
        otherwise falling back to its automatically generated name.

        If no matching permission set is found, the original validation
        error is returned unchanged.

        Args:
            error: The original Django validation error.
            fields: Field names used to identify the existing permission set.
            message: Validation message template containing the
                permission_set_name placeholder.

        Returns:
            A validation error containing the existing permission set's
            name, or the original error if no match is found.
        """
        matches = type(self).objects.filter(
            **{field: getattr(self, field) for field in fields}
        )

        if not self._state.adding and self.pk is not None:
            matches = matches.exclude(pk=self.pk)

        existing = matches.first()

        if existing is None:
            return error

        return ValidationError(
            message,
            code=error.code,
            params={"permission_set_name": (existing.display_name or existing.name)},
        )

    def save(self, *args, **kwargs):
        """Generate the display name before saving"""
        self.name = self._generate_display_name()
        super().save(*args, **kwargs)

    def _generate_display_name(self):
        """
        Generate display name using the selected dropdown labels.
        This uses the form's choice labels, not database lookups.
        """

        def format_field(field_name: str, field_value: str, label: str) -> str | None:
            """
            Format a single field for display.

            Args:
                field_name: The field identifier (e.g., "theme", "sub-theme")
                field_value: The stored value (ID or WILDCARD_ID_VALUE)
                label: The display label (e.g., "Theme", "Sub-theme")

            Returns:
                Formatted string or None if field is empty
            """
            if not field_value:
                return None

            if field_value == WILDCARD_ID_VALUE:
                return f"{label}: * (All)"

            # For other fields, use choice label lookup
            choice_label = self._get_choice_label(field_name, field_value)
            return f"{label}: {choice_label}"

        fields = [
            ("theme", self.theme, "Theme"),
            ("sub-theme", self.sub_theme, "Sub-theme"),
            ("topic", self.topic, "Topic"),
            ("metric", self.metric, "Metric"),
            ("geography_type", self.geography_type, "Geography Type"),
            ("geography", self.geography, "Geography"),
        ]

        parts = [p for p in starmap(format_field, fields) if p is not None]

        return " | ".join(parts) if parts else "Permission Set (Not Configured)"

    def _get_choice_label(self, field_name: str, value: str) -> str:
        """Get the display label for a choice field"""

        field_lookup_map = {
            "theme": get_all_theme_names_and_ids,
            "sub-theme": get_all_sub_theme_names_and_ids,
            "topic": get_all_topic_names_and_ids,
            "metric": get_all_metric_names_and_ids,
            "geography_type": get_all_geography_type_names_and_ids,
            "geography": get_all_geography_names_and_codes,
        }

        # Get the appropriate lookup function
        lookup_func = field_lookup_map.get(field_name)

        if lookup_func:
            choices = lookup_func()
            return self._find_label_in_choices(choices, value)

        return value

    @staticmethod
    def _find_label_in_choices(choices: list[tuple], value: str) -> str:
        """
        Find the label for a given value in a list of (value, label) tuples.

        Args:
            choices: List of (value, label) tuples
            value: The value to look up

        Returns:
            The label if found, otherwise the original value
        """
        return next(
            (label for choice_value, label in choices if choice_value == value),
            value,  # default if not found
        )

    def __str__(self):
        return self.display_name or self.name or f"Permission Set {self.id}"
