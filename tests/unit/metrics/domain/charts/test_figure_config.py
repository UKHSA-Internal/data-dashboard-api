from metrics.domain.charts.chart_settings.base import (
    LEGEND_MAX_HEIGHT,
    get_legend_y_position,
)
from metrics.domain.charts.chart_settings.single_category import (
    COMPACT_X_AXIS_NTICKS,
    FULL_WIDTH_X_AXIS_NTICKS,
    X_AXIS_TITLE_STANDOFF_PX,
)
from metrics.domain.charts.chart_settings.subplot_chart_settings import (
    SUBPLOT_LEGEND_Y_POSITION_WITH_X_AXIS_TITLE,
    SUBPLOT_X_AXIS_TITLE_Y_POSITION,
)
from metrics.domain.charts.figure_config import build_figure_config

MINIMUM_EXPECTED_COMPACT_HEIGHT = 400
EXPECTED_NINE_BAR_COMPACT_HEIGHT = 425
EXPECTED_ROTATED_LEGEND_WITH_TITLE_Y_POSITION = -0.35
EXPECTED_ROTATED_SUBPLOT_LEGEND_WITH_TITLE_Y_POSITION = -0.35
EXPECTED_Y_AXIS_TITLE_TOP_MARGIN = 30


class TestBuildFigureConfig:
    def test_builds_three_non_rotated_modes_for_ineligible_chart(self):
        figure = {
            "data": [
                {
                    "type": "scatter",
                    "x": ["2026-01-01"],
                    "y": [10],
                    "hovertemplate": "%{x|%d %b %Y}: %{y:,}",
                }
            ],
            "layout": {
                "xaxis": {"type": "date", "nticks": 5},
                "yaxis": {"title": {"text": "Cases"}},
                "shapes": [{"type": "line", "x0": 0, "x1": 1}],
                "annotations": [{"text": "Latest data"}],
            },
        }

        config = build_figure_config(figure=figure)

        assert config["full"]["layout"]["xaxis"]["nticks"] == (FULL_WIDTH_X_AXIS_NTICKS)
        assert config["compact"]["layout"]["xaxis"]["nticks"] == (COMPACT_X_AXIS_NTICKS)
        assert config["compact_rotated"]["data"] == config["compact"]["data"]
        assert config["compact_rotated"]["layout"] == {
            **config["compact"]["layout"],
            "height": MINIMUM_EXPECTED_COMPACT_HEIGHT,
        }
        assert config["compact"]["data"] == config["full"]["data"]
        for mode in ("full", "compact", "compact_rotated"):
            layout = config[mode]["layout"]
            assert "title" not in layout["yaxis"]
            assert layout["annotations"] == [
                {"text": "Latest data"},
                {
                    "text": "Cases",
                    "xref": "paper",
                    "yref": "paper",
                    "x": 0,
                    "y": 1,
                    "yshift": 5,
                    "xanchor": "left",
                    "yanchor": "bottom",
                    "showarrow": False,
                    "align": "left",
                    "textangle": 0,
                    "font": {"size": 14},
                },
            ]
            assert layout["margin"]["t"] == EXPECTED_Y_AXIS_TITLE_TOP_MARGIN

    def test_preserves_a_larger_existing_top_margin(self):
        config = build_figure_config(
            figure={
                "data": [],
                "layout": {
                    "xaxis": {},
                    "yaxis": {"title": {"text": "Cases"}},
                    "margin": {"l": 5, "r": 6, "b": 7, "t": 80},
                },
            }
        )

        for mode in ("full", "compact", "compact_rotated"):
            assert config[mode]["layout"]["margin"] == {
                "l": 5,
                "r": 6,
                "b": 7,
                "t": 80,
            }

    def test_preserves_y_axis_title_without_wrapping(self):
        title = "Laboratory-confirmed cases by specimen date and reporting region"
        config = build_figure_config(
            figure={
                "data": [],
                "layout": {
                    "xaxis": {},
                    "yaxis": {"title": {"text": title}},
                },
            }
        )

        for mode in ("full", "compact", "compact_rotated"):
            assert config[mode]["layout"]["annotations"][-1]["text"] == title

    def test_keeps_compact_unrotated_and_rotates_compact_rotated(self):
        figure = {
            "data": [
                {
                    "type": "bar",
                    "x": [f"Category {index}" for index in range(7)],
                    "y": list(range(7)),
                    "hovertemplate": "%{x}: %{y:.1f}",
                    "error_y": {"array": [2] * 7, "visible": True},
                }
            ],
            "layout": {
                "xaxis": {
                    "title": {
                        "text": "Category",
                        "font": {"family": "Arial", "color": "#0b0c0c"},
                        "standoff": X_AXIS_TITLE_STANDOFF_PX,
                    }
                },
                "yaxis": {"title": {"text": "Percentage"}},
                "margin": {"l": 0, "r": 0, "b": 0, "t": 0},
                "shapes": [
                    {
                        "type": "line",
                        "x0": 0,
                        "x1": 1,
                        "y0": 90,
                        "y1": 90,
                        "xref": "paper",
                        "yref": "y",
                    }
                ],
            },
        }

        config = build_figure_config(figure=figure, rotate_compact=True)

        assert config["compact"]["data"] == config["full"]["data"]
        assert config["compact"]["data"][0]["orientation"] == "v"
        assert config["compact"]["layout"]["xaxis"]["title"]["text"] == ("Category")
        assert config["full"]["layout"]["xaxis"]["title"]["standoff"] == (
            X_AXIS_TITLE_STANDOFF_PX
        )
        assert config["compact"]["layout"]["xaxis"]["title"]["standoff"] == (
            X_AXIS_TITLE_STANDOFF_PX
        )

        rotated_trace = config["compact_rotated"]["data"][0]
        assert rotated_trace["x"] == list(range(7))
        assert rotated_trace["y"] == [f"Category {index}" for index in range(7)]
        assert rotated_trace["orientation"] == "h"
        assert rotated_trace["hovertemplate"] == "%{y}: %{x:.1f}"
        assert rotated_trace["error_x"] == {
            "array": [2] * 7,
            "visible": True,
        }
        assert rotated_trace["error_y"] == {"visible": False}

        rotated_layout = config["compact_rotated"]["layout"]
        assert rotated_layout["xaxis"]["title"]["text"] == "Percentage"
        assert "standoff" not in rotated_layout["xaxis"]["title"]
        assert "title" not in rotated_layout["yaxis"]
        assert rotated_layout["yaxis"]["tickmode"] == "array"
        assert rotated_layout["yaxis"]["tickvals"] == [
            f"Category {index}" for index in range(7)
        ]
        assert rotated_layout["yaxis"]["ticktext"] == [
            f"Category {index}" for index in range(7)
        ]
        assert rotated_layout["yaxis"]["tickangle"] == 0
        assert rotated_layout["yaxis"]["autorange"] == "reversed"
        assert rotated_layout["annotations"] == [
            {
                "text": "Category",
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": 1,
                "yshift": 5,
                "xanchor": "left",
                "yanchor": "bottom",
                "showarrow": False,
                "align": "left",
                "textangle": 0,
                "font": {"family": "Arial", "color": "#0b0c0c", "size": 14},
            }
        ]
        assert rotated_layout["margin"] == {
            "l": 0,
            "r": 0,
            "b": 0,
            "t": EXPECTED_Y_AXIS_TITLE_TOP_MARGIN,
        }
        assert rotated_layout["height"] == MINIMUM_EXPECTED_COMPACT_HEIGHT
        assert rotated_layout["shapes"] == [
            {
                "type": "line",
                "x0": 90,
                "x1": 90,
                "y0": 0,
                "y1": 1,
                "xref": "x",
                "yref": "paper",
            }
        ]

    def test_sizes_rotated_height_by_distinct_stacked_bar_categories(self):
        categories = [f"Category {index}" for index in range(9)]
        config = build_figure_config(
            figure={
                "data": [
                    {"type": "bar", "x": categories, "y": list(range(9))},
                    {"type": "bar", "x": categories, "y": list(range(9))},
                ],
                "layout": {},
            },
            rotate_compact=True,
        )

        assert config["compact_rotated"]["layout"]["height"] == (
            EXPECTED_NINE_BAR_COMPACT_HEIGHT
        )
        assert "height" not in config["compact"]["layout"]

    @staticmethod
    def _build_bar_figure(*, stacked: bool) -> dict:
        legend = {
            "orientation": "h",
            "x": 0.5,
            "xanchor": "center",
            "y": 1,
            "yanchor": "bottom",
        }
        layout = {
            "legend": legend,
            "xaxis": {},
            "yaxis": {},
        }
        if stacked:
            layout["barmode"] = "stack"

        return {
            "data": [
                {"type": "bar", "name": "First", "x": ["A"], "y": [10]},
                {"type": "bar", "name": "Second", "x": ["A"], "y": [20]},
            ],
            "layout": layout,
        }

    def test_leaves_legend_order_unset_for_non_rotated_stacked_bar_chart(self):
        figure = self._build_bar_figure(stacked=True)

        config = build_figure_config(figure=figure)

        for mode in ("full", "compact", "compact_rotated"):
            assert config[mode]["layout"]["legend"] == {
                **figure["layout"]["legend"],
                "yref": "paper",
                "y": -0.2,
                "yanchor": "top",
                "maxheight": LEGEND_MAX_HEIGHT,
            }
        assert "traceorder" not in figure["layout"]["legend"]

    def test_applies_simple_legend_position_to_all_responsive_modes(self):
        for x_axis_title in (None, {"text": "Date"}, "Date"):
            figure = self._build_bar_figure(stacked=False)
            if x_axis_title:
                figure["layout"]["xaxis"]["title"] = x_axis_title

            config = build_figure_config(figure=figure)

            for mode in ("full", "compact", "compact_rotated"):
                legend = config[mode]["layout"]["legend"]
                assert legend["y"] == get_legend_y_position(
                    has_x_axis_title=bool(x_axis_title)
                )
                assert legend["yref"] == "paper"
                assert legend["yanchor"] == "top"
                assert legend["maxheight"] == LEGEND_MAX_HEIGHT

    def test_moves_legend_lower_for_nulti_line_x_axis_ticks(self):
        multi_line_axis_configs = (
            {"tickformat": "%b<br>%Y"},
            {"ticktext": ["Jan<br>2027"]},
            {"tickformatstops": [{"dtickrange": ["M1", "M12"], "value": "%b<br>%Y"}]},
        )

        for x_axis in multi_line_axis_configs:
            for x_axis_title in (None, {"text": "Date"}):
                figure = self._build_bar_figure(stacked=False)
                figure["layout"]["xaxis"] = {**x_axis}
                if x_axis_title:
                    figure["layout"]["xaxis"]["title"] = x_axis_title

                config = build_figure_config(figure=figure)

                for mode in ("full", "compact", "compact_rotated"):
                    assert config[mode]["layout"]["legend"]["y"] == (
                        get_legend_y_position(
                            has_x_axis_title=bool(x_axis_title),
                            has_multi_line_x_axis_ticks=True,
                        )
                    )

    def test_treats_below_plot_subplot_annotation_as_an_x_axis_title(self):
        figure = self._build_bar_figure(stacked=False)
        figure["layout"]["annotations"] = [
            {
                "text": "Date",
                "x": 0.5,
                "y": -0.2,
                "xref": "paper",
                "yref": "paper",
                "xanchor": "center",
                "yanchor": "bottom",
                "showarrow": False,
            }
        ]

        config = build_figure_config(figure=figure)

        for mode in ("full", "compact", "compact_rotated"):
            assert config[mode]["layout"]["legend"]["y"] == (
                get_legend_y_position(has_x_axis_title=True)
            )

    def test_uses_bottom_legend_with_normal_order_for_rotated_stacked_bar_chart(self):
        figure = self._build_bar_figure(stacked=True)

        config = build_figure_config(figure=figure, rotate_compact=True)

        assert config["compact_rotated"]["layout"]["legend"] == {
            **figure["layout"]["legend"],
            "yref": "paper",
            "y": -0.2,
            "yanchor": "top",
            "maxheight": LEGEND_MAX_HEIGHT,
            "traceorder": "normal",
        }
        assert config["full"]["layout"]["legend"]["maxheight"] == (LEGEND_MAX_HEIGHT)
        assert config["compact"]["layout"]["legend"]["maxheight"] == (LEGEND_MAX_HEIGHT)
        assert "traceorder" not in figure["layout"]["legend"]

    def test_leaves_legend_order_unset_for_non_rotated_non_stacked_bar_chart(self):
        figure = self._build_bar_figure(stacked=False)

        config = build_figure_config(figure=figure)

        for mode in ("full", "compact", "compact_rotated"):
            assert config[mode]["layout"]["legend"]["y"] == (
                get_legend_y_position(has_x_axis_title=False)
            )
            assert config[mode]["layout"]["legend"]["maxheight"] == (LEGEND_MAX_HEIGHT)
            assert "traceorder" not in config[mode]["layout"]["legend"]
        assert "traceorder" not in figure["layout"]["legend"]

    def test_uses_bottom_legend_without_setting_order_for_rotated_non_stacked_chart(
        self,
    ):
        figure = self._build_bar_figure(stacked=False)

        config = build_figure_config(figure=figure, rotate_compact=True)

        assert config["compact_rotated"]["layout"]["legend"] == {
            **figure["layout"]["legend"],
            "yref": "paper",
            "y": -0.2,
            "yanchor": "top",
            "maxheight": LEGEND_MAX_HEIGHT,
        }
        assert "traceorder" not in config["compact_rotated"]["layout"]["legend"]
        assert "traceorder" not in figure["layout"]["legend"]

    def test_moves_rotated_legend_lower_when_displayed_x_axis_has_title(self):
        figure = self._build_bar_figure(stacked=False)
        figure["layout"]["yaxis"]["title"] = {"text": "Percentage"}

        config = build_figure_config(figure=figure, rotate_compact=True)

        rotated_layout = config["compact_rotated"]["layout"]
        assert rotated_layout["xaxis"]["title"] == {"text": "Percentage"}
        assert rotated_layout["legend"]["y"] == (
            EXPECTED_ROTATED_LEGEND_WITH_TITLE_Y_POSITION
        )

    def test_moves_rotated_subplot_legend_lower_for_bottom_x_axis_title(self):
        config = build_figure_config(
            figure={
                "data": [{"type": "bar", "x": ["A"], "y": [10]}],
                "layout": {
                    "legend": {},
                    "xaxis": {"domain": [0, 0.4]},
                    "yaxis": {"title": {"text": "Percentage"}},
                    "xaxis2": {"domain": [0.6, 1]},
                    "yaxis2": {},
                },
            },
            rotate_compact=True,
            rotate_subplot_grid=True,
        )

        rotated_layout = config["compact_rotated"]["layout"]
        assert "title" not in rotated_layout["xaxis"]
        assert rotated_layout["xaxis2"]["title"] == {"text": "Percentage"}
        assert rotated_layout["legend"]["y"] == (
            EXPECTED_ROTATED_SUBPLOT_LEGEND_WITH_TITLE_Y_POSITION
        )

    def test_preserves_rotated_subplot_titles_and_category_order(self):
        categories = ["England", "North East", "Darlington"]
        first_subplot_title = "<b>6-in-1</b><br>(1 year)"
        second_subplot_title = "<b>6-in-1</b><br>(2 years)"
        config = build_figure_config(
            figure={
                "data": [
                    {
                        "type": "bar",
                        "x": [category],
                        "y": [90 + index],
                        "xaxis": axis_reference,
                        "yaxis": axis_reference.replace("x", "y"),
                    }
                    for axis_reference in ("x", "x2")
                    for index, category in enumerate(categories)
                ],
                "layout": {
                    "legend": {},
                    "annotations": [
                        {
                            "text": "Vaccination type",
                            "x": 0.5,
                            "y": SUBPLOT_X_AXIS_TITLE_Y_POSITION,
                            "xref": "paper",
                            "yref": "paper",
                            "xanchor": "center",
                            "yanchor": "top",
                            "showarrow": False,
                            "font": {"family": "Arial"},
                        }
                    ],
                    "xaxis": {
                        "domain": [0, 0.4],
                        "ticktext": [first_subplot_title],
                        "tickvals": [1],
                    },
                    "yaxis": {"domain": [0, 1]},
                    "xaxis2": {
                        "domain": [0.6, 1],
                        "ticktext": [second_subplot_title],
                        "tickvals": [1],
                    },
                    "yaxis2": {"domain": [0, 1]},
                },
            },
            rotate_compact=True,
            rotate_subplot_grid=True,
        )

        rotated_config = config["compact_rotated"]
        rotated_layout = rotated_config["layout"]

        assert config["full"]["layout"]["annotations"][0]["y"] == (
            SUBPLOT_X_AXIS_TITLE_Y_POSITION
        )
        assert config["full"]["layout"]["annotations"][0]["yanchor"] == "top"
        assert config["full"]["layout"]["legend"]["y"] == (
            SUBPLOT_LEGEND_Y_POSITION_WITH_X_AXIS_TITLE
        )
        assert config["compact"]["layout"]["legend"]["y"] == (
            SUBPLOT_LEGEND_Y_POSITION_WITH_X_AXIS_TITLE
        )
        assert rotated_layout["legend"]["y"] == get_legend_y_position(
            has_x_axis_title=False
        )
        assert rotated_layout["yaxis"]["ticktext"] == [first_subplot_title]
        assert rotated_layout["yaxis2"]["ticktext"] == [second_subplot_title]
        assert rotated_layout["yaxis"]["tickvals"] == [1]
        assert rotated_layout["yaxis2"]["tickvals"] == [1]
        assert "tickmode" not in rotated_layout["yaxis"]
        assert rotated_layout["yaxis"]["autorange"] == "reversed"
        assert rotated_layout["yaxis2"]["autorange"] == "reversed"
        assert rotated_layout["annotations"] == [
            {
                "text": "Vaccination type",
                "xref": "paper",
                "yref": "paper",
                "x": 0,
                "y": 1,
                "yshift": 5,
                "xanchor": "center",
                "yanchor": "bottom",
                "showarrow": False,
                "align": "center",
                "textangle": 0,
                "font": {"family": "Arial", "size": 14},
            }
        ]
        assert [trace["y"][0] for trace in rotated_config["data"]] == [
            *categories,
            *categories,
        ]

    def test_handles_invalid_rotated_subplot_domains(self):
        for invalid_domain in (None, [0], ["start", 1]):
            config = build_figure_config(
                figure={
                    "data": [],
                    "layout": {
                        "xaxis": {"domain": invalid_domain},
                        "yaxis": {},
                    },
                },
                rotate_compact=True,
                rotate_subplot_grid=True,
            )

            rotated_y_axis = config["compact_rotated"]["layout"]["yaxis"]
            if invalid_domain is None:
                assert "domain" not in rotated_y_axis
            else:
                assert rotated_y_axis["domain"] == invalid_domain

    def test_handles_rotated_subplot_grid_without_axes(self):
        config = build_figure_config(
            figure={"data": [], "layout": {}},
            rotate_compact=True,
            rotate_subplot_grid=True,
        )

        assert config["compact_rotated"]["layout"] == {
            "margin": {"l": 104, "r": 24, "b": 128, "t": 30},
            "height": MINIMUM_EXPECTED_COMPACT_HEIGHT,
        }

    def test_wraps_long_rotated_labels(self):
        long_category = "Bournemouth, Christchurch and Poole"
        categories = [long_category, *[f"Category {index}" for index in range(7)]]

        config = build_figure_config(
            figure={
                "data": [{"type": "bar", "x": categories, "y": list(range(8))}],
                "layout": {"xaxis": {}, "yaxis": {}},
            },
            rotate_compact=True,
        )

        rotated_layout = config["compact_rotated"]["layout"]
        assert rotated_layout["yaxis"]["tickvals"] == categories
        assert rotated_layout["yaxis"]["ticktext"][0] == (
            "Bournemouth,<br>Christchurch and<br>Poole"
        )
        assert rotated_layout["yaxis"]["autorange"] == "reversed"
        assert rotated_layout["height"] == MINIMUM_EXPECTED_COMPACT_HEIGHT

        assert "ticktext" not in config["compact"]["layout"]["xaxis"]
        assert "autorange" not in config["compact"]["layout"]["xaxis"]

    def test_preserves_non_string_and_empty_rotated_category_labels(self):
        categories = [1, ""]

        config = build_figure_config(
            figure={
                "data": [{"type": "bar", "x": categories, "y": [10, 20]}],
                "layout": {"xaxis": {}, "yaxis": {}},
            },
            rotate_compact=True,
        )

        rotated_y_axis = config["compact_rotated"]["layout"]["yaxis"]
        assert rotated_y_axis["tickvals"] == categories
        assert rotated_y_axis["ticktext"] == categories

    def test_rotates_subplot_axis_positions_and_axis_references(self):
        config = build_figure_config(
            figure={
                "data": [{"type": "bar", "x": ["A"], "y": [1]}],
                "layout": {
                    "xaxis2": {
                        "anchor": "y2",
                        "domain": [0.0, 0.4],
                        "matches": "x",
                        "scaleanchor": None,
                    },
                    "yaxis2": {
                        "position": 0.5,
                        "matches": "y",
                        "scaleanchor": "y2",
                    },
                },
            },
            rotate_compact=True,
        )

        rotated_layout = config["compact_rotated"]["layout"]
        assert rotated_layout["xaxis2"] == {
            "anchor": "y2",
            "domain": [0.0, 0.4],
            "matches": "x",
            "scaleanchor": "x2",
        }
        assert rotated_layout["yaxis2"] == {
            "position": 0.5,
            "matches": "y",
            "scaleanchor": None,
        }

    def test_rotates_partial_path_shapes(self):
        config = build_figure_config(
            figure={
                "data": [{"type": "bar", "x": ["A"], "y": [1]}],
                "layout": {
                    "shapes": [
                        {
                            "type": "path",
                            "path": "M 1 2 L -3.5 .4",
                            "x0": 10,
                            "y1": 20,
                            "xref": "x2",
                        }
                    ]
                },
            },
            rotate_compact=True,
        )

        assert config["compact_rotated"]["layout"]["shapes"] == [
            {
                "type": "path",
                "path": "M 2 1 L .4 -3.5",
                "y0": 10,
                "x1": 20,
                "xref": "x",
                "yref": "y2",
            }
        ]

    def test_rotates_axis_and_paper_annotations_but_not_watermarks(self):
        watermark = {
            "text": "UKHSA",
            "x": 0.5,
            "y": 0.5,
            "xref": "paper",
            "yref": "paper",
        }
        config = build_figure_config(
            figure={
                "data": [{"type": "bar", "x": ["A"], "y": [1]}],
                "layout": {
                    "xaxis": {"title": {"text": "Category"}},
                    "yaxis": {},
                    "annotations": [
                        watermark,
                        {
                            "text": "Threshold",
                            "x": 1,
                            "y": 2,
                            "xref": "x2",
                            "yref": "y2",
                            "xanchor": "unsupported",
                            "yanchor": "unsupported",
                        },
                        {
                            "text": "Axis title",
                            "x": 0.2,
                            "y": 0.8,
                            "xref": "paper",
                            "yref": "paper",
                            "xanchor": "left",
                            "yanchor": "top",
                        },
                    ],
                },
            },
            rotate_compact=True,
        )

        annotations = config["compact_rotated"]["layout"]["annotations"]
        assert annotations[0] == watermark
        assert annotations[1] == {
            "text": "Threshold",
            "x": 2,
            "y": 1,
            "xref": "x2",
            "yref": "y2",
            "xanchor": "auto",
            "yanchor": "auto",
        }
        assert annotations[2] == {
            "text": "Axis title",
            "x": 0.8,
            "y": 0.2,
            "xref": "paper",
            "yref": "paper",
            "xanchor": "right",
            "yanchor": "bottom",
            "textangle": -90,
        }
        assert annotations[3] == {
            "text": "Category",
            "xref": "paper",
            "yref": "paper",
            "x": 0,
            "y": 1,
            "yshift": 5,
            "xanchor": "left",
            "yanchor": "bottom",
            "showarrow": False,
            "align": "left",
            "textangle": 0,
            "font": {"size": 14},
        }

    def test_handles_invalid_figure_parts_and_trace_values(self):
        empty_mode = {"data": [], "layout": {}}
        assert build_figure_config(figure=None) == {
            "full": empty_mode,
            "compact": empty_mode,
            "compact_rotated": empty_mode,
        }

        config = build_figure_config(
            figure={
                "data": [
                    None,
                    {"type": "scatter"},
                    {
                        "type": "bar",
                        "x": "not-a-category-list",
                        "y": [1],
                        "hovertemplate": None,
                    },
                ],
                "layout": "not-a-layout",
            },
            rotate_compact=True,
        )

        assert config["compact_rotated"] == {
            "data": [
                {},
                {
                    "x": [1],
                    "y": "not-a-category-list",
                    "hovertemplate": None,
                    "orientation": "h",
                },
            ],
            "layout": {"height": MINIMUM_EXPECTED_COMPACT_HEIGHT},
        }

        assert build_figure_config(
            figure={"data": "not-traces", "layout": "not-a-layout"}
        ) == {
            "full": empty_mode,
            "compact": empty_mode,
            "compact_rotated": empty_mode,
        }

    def test_returns_consistent_three_mode_contract_for_empty_figure(self):
        empty_mode = {"data": [], "layout": {}}

        assert build_figure_config(figure={}) == {
            "full": empty_mode,
            "compact": empty_mode,
            "compact_rotated": empty_mode,
        }
