from dataclasses import dataclass

from rest_framework import serializers

from metrics.domain.chart_axis_groups import (
    X_DOMINANT_CHARTS,
    Y_DOMINANT_CHARTS,
)
from metrics.domain.common.utils import (
    DEFAULT_X_AXIS,
    DEFAULT_Y_AXIS,
    ChartAxisFields,
    ChartTypes,
    DataSourceFileType,
    extract_metric_group_from_metric,
)
from metrics.domain.tables.dual_category import build_dual_category_plot_params

VALID_BUTTERFLY_SEGMENT_COUNT = 2


def _validate_axes_for_chart_type(
    chart_type: str,
    x_axis: str,
    y_axis: str,
) -> None:
    """
    Validate that x_axis and y_axis are appropriate for the given chart type.

    For X-dominant charts (stacked_bar): x_axis should not be 'metric' and must be a valid field.
    For Y-dominant charts (butterfly): y_axis should not be 'metric' and must be a valid field.

    Args:
        chart_type: The chart type (e.g., 'stacked_bar', 'butterfly')
        x_axis: The x_axis field name
        y_axis: The y_axis field name

    Raises:
        serializers.ValidationError: If the axis configuration is invalid for the chart type
    """
    is_x_dominant = chart_type in X_DOMINANT_CHARTS
    is_y_dominant = chart_type in Y_DOMINANT_CHARTS

    if is_x_dominant and y_axis != ChartAxisFields.metric.name:
        raise serializers.ValidationError(
            {"y_axis": (f"For {chart_type} charts, 'y_axis' value has to be 'metric'.")}
        )

    if is_y_dominant and x_axis != ChartAxisFields.metric.name:
        raise serializers.ValidationError(
            {"x_axis": (f"For {chart_type} charts, 'x_axis' value has to be 'metric'.")}
        )

    if is_x_dominant:
        _validate_grouping_axis(chart_type=chart_type, axis_name="x_axis", axis=x_axis)

    if is_y_dominant:
        _validate_grouping_axis(chart_type=chart_type, axis_name="y_axis", axis=y_axis)


def _validate_grouping_axis(chart_type: str, axis_name: str, axis: str) -> None:
    """
    Validate that the grouping axis is a valid field which is not 'metric'.

    Args:
        chart_type: The chart type (e.g., 'stacked_bar', 'butterfly')
        axis_name: The name of the grouping axis (e.g., 'x_axis', 'y_axis')
        axis: The grouping axis field name

    Raises:
        serializers.ValidationError: If the grouping axis is 'metric' or not a valid field
    """
    valid_grouping_fields = [
        field.name
        for field in ChartAxisFields
        if field.name != ChartAxisFields.metric.name
    ]

    if axis not in valid_grouping_fields:
        raise serializers.ValidationError(
            {
                axis_name: (
                    f"For {chart_type} charts, '{axis_name}' value has to be one of "
                    f"{valid_grouping_fields}."
                )
            }
        )


def validate_dual_category_fields(attrs: dict) -> dict:
    """
    Validate the fields for a dual category request.

    Args:
        attrs: The attributes to validate.

    Returns:
        The validated attributes.

    Raises:
        serializers.ValidationError: If the fields are invalid.
    """
    x_axis = attrs.get("x_axis") or DEFAULT_X_AXIS
    y_axis = attrs.get("y_axis") or DEFAULT_Y_AXIS
    primary_field_values = attrs.get("primary_field_values") or []
    metric = attrs["static_fields"]["metric"]
    metric_group = extract_metric_group_from_metric(metric=metric)
    is_timeseries_data = DataSourceFileType[metric_group].is_timeseries
    is_butterfly_chart = attrs["chart_type"] == ChartTypes.butterfly.value

    if is_timeseries_data:
        if primary_field_values:
            raise serializers.ValidationError(
                {
                    "primary_field_values": (
                        "This field should not be provided for timeseries data."
                    )
                }
            )
        if x_axis != ChartAxisFields.date.name:
            raise serializers.ValidationError(
                {"x_axis": ("This field should be set to 'date' for timeseries data.")}
            )
    elif not primary_field_values:
        raise serializers.ValidationError(
            {"primary_field_values": "This field is required for headline data."}
        )

    if is_butterfly_chart:
        segments = attrs["segments"]
        if len(segments) != VALID_BUTTERFLY_SEGMENT_COUNT:
            raise serializers.ValidationError(
                {"segments": "Exactly 2 segments required for Butterfly chart."}
            )

    _validate_axes_for_chart_type(
        chart_type=attrs["chart_type"],
        x_axis=x_axis,
        y_axis=y_axis,
    )

    return attrs


@dataclass(frozen=True)
class DualCategoryRequestContext:
    x_axis: str
    y_axis: str
    primary_field_values: list[str]
    secondary_category: str
    static_fields: dict
    segments: list[dict]
    chart_type: str
    segment_secondary_values: list[str]
    metric_group: str
    is_timeseries_data: bool
    plots: list[dict]


def parse_dual_category_request(
    *,
    data: dict,
    static_fields: dict,
    chart_type: str,
) -> DualCategoryRequestContext:
    x_axis = data.get("x_axis") or DEFAULT_X_AXIS
    y_axis = data.get("y_axis") or DEFAULT_Y_AXIS
    primary_field_values = data.get("primary_field_values") or []
    secondary_category = data["secondary_category"]
    segments: list[dict] = data["segments"]
    segment_secondary_values = [
        segment["secondary_field_value"] for segment in segments
    ]

    if static_fields.get("date_from"):
        static_fields["date_from"] = static_fields["date_from"].isoformat()
    if static_fields.get("date_to"):
        static_fields["date_to"] = static_fields["date_to"].isoformat()

    metric_group = extract_metric_group_from_metric(metric=static_fields["metric"])
    is_timeseries_data = DataSourceFileType[metric_group].is_timeseries
    plots = build_dual_category_plot_params(
        x_axis=x_axis,
        y_axis=y_axis,
        chart_type=chart_type,
        static_fields=static_fields,
        segments=segments,
        secondary_category=secondary_category,
        primary_field_values=primary_field_values,
        is_timeseries_data=is_timeseries_data,
    )

    return DualCategoryRequestContext(
        x_axis=x_axis,
        y_axis=y_axis,
        primary_field_values=primary_field_values,
        secondary_category=secondary_category,
        static_fields=static_fields,
        segments=segments,
        chart_type=chart_type,
        segment_secondary_values=segment_secondary_values,
        metric_group=metric_group,
        is_timeseries_data=is_timeseries_data,
        plots=plots,
    )
