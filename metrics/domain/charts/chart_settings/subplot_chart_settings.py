import logging

from metrics.domain.charts.chart_settings.base import ChartSettings
from metrics.domain.charts.type_hints import CHART_ARGS
from metrics.domain.models import SubplotGenerationData
from metrics.domain.models.subplot_plots import SubplotChartGenerationPayload

logger = logging.getLogger(__name__)

DEFAULT_LEGEND_FONT_SIZE = 14
DEFAULT_ANNOTATION_FONT_SIZE = 14
SUBPLOT_X_AXIS_TITLE_Y_POSITION = -0.35
SUBPLOT_LEGEND_Y_POSITION_WITH_X_AXIS_TITLE = -0.5

ROTATED_SUBPLOT_MARGIN_CONFIG = {
    "l": 104,
    "r": 24,
    "b": 128,
    "t": 48,
}


class SubplotChartSettings(ChartSettings):
    def __init__(self, *, chart_generation_payload: SubplotChartGenerationPayload):
        super().__init__(chart_generation_payload=chart_generation_payload)
        self.subplot_data: SubplotGenerationData = chart_generation_payload.subplot_data

    def _get_x_axis_config(self) -> CHART_ARGS:
        return {
            "showgrid": True,
            "griddash": "dash",
            "gridcolor": "rgba(200,200,200,0.5)",
            "ticklen": 5,
            "ticks": "outside",
            "tickfont": self._get_tick_font_config(),
        }

    def _get_y_axis_config(self) -> CHART_ARGS:
        return {
            "showticklabels": False,
            "ticklen": 0,
            "ticks": "outside",
            "tickfont": self._get_tick_font_config(),
            "tickson": "boundaries",
            "showgrid": True,
            "gridcolor": "rgba(220, 220, 220, 0.7)",
            "griddash": "dash",
        }

    @staticmethod
    def get_make_subplots_config() -> CHART_ARGS:
        return {
            "rows": 1,
            "shared_xaxes": True,
            "shared_yaxes": True,
            "horizontal_spacing": 0.03,
        }

    def get_legend_config(self) -> CHART_ARGS:
        legend_config = self._get_horizontal_legend_config()
        legend_config["font"]["size"] = DEFAULT_LEGEND_FONT_SIZE
        if self._chart_generation_payload.x_axis_title:
            legend_config["y"] = SUBPLOT_LEGEND_Y_POSITION_WITH_X_AXIS_TITLE
        return legend_config

    def get_subplot_chart_config(self) -> CHART_ARGS:
        chart_config = self._get_base_chart_config()

        chart_config["legend"] = self.get_legend_config()
        chart_config["autosize"] = True
        chart_config["margin"] = {
            "l": 3,
            "b": 3,
            "t": 3,
        }

        return chart_config

    def get_subplot_xaxis_config(self) -> CHART_ARGS:
        x_axis_config = self._get_x_axis_config()
        x_axis_config["row"] = 1
        return x_axis_config

    def get_subplot_yaxis_config(self) -> CHART_ARGS:
        y_axis_config = self._get_y_axis_config()
        y_axis_config["row"] = 1

        return y_axis_config

    def get_primary_subplot_yaxis_config(self) -> CHART_ARGS:
        primary_yaxis_config = self._get_y_axis_config()

        primary_yaxis_config["row"] = 1
        primary_yaxis_config["col"] = 1
        primary_yaxis_config["showticklabels"] = True
        primary_yaxis_config["ticklen"] = 5

        primary_yaxis_config["title_text"] = self._chart_generation_payload.y_axis_title
        primary_yaxis_config["title_font"] = self._get_tick_font_config()

        return primary_yaxis_config

    def get_x_axis_title_as_annotation_config(self) -> dict:
        return {
            "annotations": [
                {
                    "text": self._chart_generation_payload.x_axis_title,
                    "x": 0.5,
                    "y": SUBPLOT_X_AXIS_TITLE_Y_POSITION,
                    "xanchor": "center",
                    "yanchor": "top",
                    "xref": "paper",
                    "yref": "paper",
                    "showarrow": False,
                    "font": {
                        **self._get_tick_font_config(),
                        "size": DEFAULT_ANNOTATION_FONT_SIZE,
                    },
                }
            ]
        }
