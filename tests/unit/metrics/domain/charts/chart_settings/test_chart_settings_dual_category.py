import datetime

import pytest

from metrics.domain.charts.chart_settings.base import (
    LEGEND_MAX_HEIGHT,
    get_legend_y_position,
)
from metrics.domain.charts.chart_settings.dual_category import DualCategoryChartSettings
from metrics.domain.charts.chart_settings.single_category import (
    COMPACT_X_AXIS_NTICKS,
    X_AXIS_TITLE_STANDOFF_PX,
)
from metrics.domain.models import ChartGenerationPayload, PlotGenerationData
from tests.conftest import fake_plot_data


@pytest.fixture()
def fake_dual_category_chart_settings(
    fake_plot_data: PlotGenerationData,
) -> DualCategoryChartSettings:
    payload = ChartGenerationPayload(
        chart_width=640,
        chart_height=400,
        plots=[fake_plot_data],
        x_axis_title="Date",
        y_axis_title="Cases",
    )
    return DualCategoryChartSettings(chart_generation_payload=payload)


class TestDualCategoryChartSettings:
    def test_x_axis_uses_responsive_tick_limit(
        self, fake_dual_category_chart_settings: DualCategoryChartSettings
    ):
        x_axis_config = fake_dual_category_chart_settings._get_x_axis_config()

        assert x_axis_config["nticks"] == COMPACT_X_AXIS_NTICKS
        assert x_axis_config["ticklabeloverflow"] == "allow"
        assert x_axis_config["automargin"] is True
        assert x_axis_config["title"]["standoff"] == X_AXIS_TITLE_STANDOFF_PX

    def test_categorical_x_axis_does_not_use_responsive_tick_limit(
        self, fake_dual_category_chart_settings: DualCategoryChartSettings
    ):
        fake_dual_category_chart_settings.plots_data[0].x_axis_values = [
            "category-1",
            "category-2",
        ]

        x_axis_config = fake_dual_category_chart_settings._get_x_axis_config()

        assert "nticks" not in x_axis_config

    def test_single_date_x_axis_uses_one_explicit_tick_across_segments(
        self, fake_dual_category_chart_settings: DualCategoryChartSettings
    ):
        single_date = datetime.date(2024, 3, 31)
        first_segment = fake_dual_category_chart_settings.plots_data[0]
        first_segment.x_axis_values = [single_date]
        second_segment = first_segment.model_copy(deep=True)
        second_segment.x_axis_values = [single_date]
        fake_dual_category_chart_settings.plots_data = [
            first_segment,
            second_segment,
        ]

        x_axis_config = fake_dual_category_chart_settings._get_x_axis_config()

        assert x_axis_config["tickmode"] == "array"
        assert x_axis_config["tickvals"] == [single_date]
        assert x_axis_config["tickformat"] == "%d %b<br>%Y"

    def test_get_legend_config(
        self, fake_dual_category_chart_settings: DualCategoryChartSettings
    ):
        """
        Given an instance of `DualCategoryChartSettings` without a legend title
        When `_get_legend_config()` is called
        Then the legend configuration is returned without a title
        """
        # Given
        chart_settings = fake_dual_category_chart_settings

        # When
        legend_config = chart_settings._get_legend_config()

        # Then
        assert legend_config == {
            "legend": {
                "font": chart_settings._get_tick_font_config(),
                "orientation": "h",
                "yref": "paper",
                "y": get_legend_y_position(has_x_axis_title=True),
                "x": 0.5,
                "xanchor": "center",
                "yanchor": "top",
                "maxheight": LEGEND_MAX_HEIGHT,
                "entrywidth": 80,
            },
        }

    def test_get_legend_config_without_x_axis_title(
        self, fake_dual_category_chart_settings: DualCategoryChartSettings
    ):
        fake_dual_category_chart_settings._chart_generation_payload.x_axis_title = ""

        legend_config = fake_dual_category_chart_settings._get_legend_config()

        assert legend_config["legend"]["y"] == get_legend_y_position(
            has_x_axis_title=False
        )
        assert legend_config["legend"]["maxheight"] == LEGEND_MAX_HEIGHT

    def test_get_legend_config_includes_legend_title_when_provided(
        self, fake_dual_category_chart_settings: DualCategoryChartSettings
    ):
        """
        Given an instance of `DualCategoryChartSettings` with a legend title
        When `_get_legend_config()` is called
        Then the legend configuration includes a formatted title
        """
        # Given
        chart_settings = fake_dual_category_chart_settings
        legend_title = "Age group"
        chart_settings._chart_generation_payload.legend_title = legend_title

        # When
        legend_config = chart_settings._get_legend_config()

        # Then
        assert legend_config == {
            "legend": {
                "font": chart_settings._get_tick_font_config(),
                "orientation": "h",
                "yref": "paper",
                "y": get_legend_y_position(has_x_axis_title=True),
                "x": 0.5,
                "xanchor": "center",
                "yanchor": "top",
                "maxheight": LEGEND_MAX_HEIGHT,
                "entrywidth": 80,
                "title": {
                    "text": f"<b>{legend_title}</b>",
                    "side": "top",
                },
            },
        }

    def test_get_stacked_bar_chart_config(
        self, fake_dual_category_chart_settings: DualCategoryChartSettings
    ):
        """
        Given an instance of `DualCategoryChartSettings`
        When `get_stacked_bar_chart_config()` is called
        Then stacked bar layout and legend settings are merged
        """
        # Given
        chart_settings = fake_dual_category_chart_settings

        # When
        stacked_bar_config = chart_settings.get_stacked_bar_chart_config()

        expected_config = {
            **chart_settings._get_base_chart_config(),
            **chart_settings._get_legend_config(),
            "barmode": "stack",
        }

        # Then
        assert stacked_bar_config == expected_config
