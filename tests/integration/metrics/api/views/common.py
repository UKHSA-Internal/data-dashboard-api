import datetime
from http import HTTPStatus

import pytest
from rest_framework.response import Response
from rest_framework.test import APIClient

from metrics.data.models.core_models import CoreTimeSeries
from tests.factories.metrics.headline import CoreHeadlineFactory
from tests.factories.metrics.time_series import CoreTimeSeriesFactory

HEADLINE_STATIC_FIELDS = {
    "theme": "infectious_disease",
    "sub_theme": "respiratory",
    "topic": "COVID-19",
    "metric": "COVID-19_headline_positivity_latest",
    "geography": "England",
    "geography_type": "Nation",
    "sex": "all",
    "age": "all",
    "stratum": "default",
    "date_from": "2020-05-21",
    "date_to": "2026-05-21",
}


def get_static_fields(metric, core_timeseries):
    return {
        "theme": metric.topic.sub_theme.theme.name,
        "sub_theme": metric.topic.sub_theme.name,
        "topic": metric.topic.name,
        "metric": metric.name,
        "geography": core_timeseries.geography.name,
        "geography_type": core_timeseries.geography.geography_type.name,
        "date_from": "2000-01-01",
        "date_to": datetime.date.today(),
    }


@pytest.mark.django_db
class DualCategoryBadRequestsTestMixin:
    """
    Shared bad-request validation tests for the dual-category downloads
    and tables endpoints.

    Subclasses must set `path` to the endpoint under test.
    `extra_payload_fields` can be overridden to add endpoint-specific
    payload fields (e.g. `file_format` for the downloads endpoint).
    """

    path: str
    extra_payload_fields: dict = {}

    def test_returns_bad_request_when_primary_field_values_provided_for_timeseries_data(
        self,
    ):
        """
        Given a dual-category timeseries payload with `primary_field_values` set
        When the dual-category endpoint is called
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `primary_field_values` field
        """
        # Given
        client = APIClient()
        core_timeseries: CoreTimeSeries = CoreTimeSeriesFactory.create_record()
        metric = core_timeseries.metric

        payload = {
            **self.extra_payload_fields,
            "x_axis": "date",
            "y_axis": "metric",
            "primary_field_values": ["all"],
            "secondary_category": "age",
            "static_fields": get_static_fields(metric, core_timeseries),
            "segments": [{"secondary_field_value": "all", "label": "All ages"}],
        }

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "primary_field_values" in response.data

    def test_returns_bad_request_when_x_axis_is_not_date_for_timeseries_data(
        self,
    ):
        """
        Given a dual-category timeseries payload with a non-`date` `x_axis`
        When the dual-category endpoint is called
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `x_axis` field
        """
        # Given
        client = APIClient()
        core_timeseries: CoreTimeSeries = CoreTimeSeriesFactory.create_record()
        metric = core_timeseries.metric

        payload = {
            **self.extra_payload_fields,
            "x_axis": "age",
            "y_axis": "metric",
            "secondary_category": "age",
            "static_fields": get_static_fields(metric, core_timeseries),
            "segments": [{"secondary_field_value": "all", "label": "All ages"}],
        }

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "x_axis" in response.data

    def test_returns_bad_request_when_primary_field_values_missing_for_headline_data(
        self,
    ):
        """
        Given a dual-category headline payload without `primary_field_values`
        When the dual-category endpoint is called
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `primary_field_values` field
        """
        # Given
        client = APIClient()
        CoreHeadlineFactory.create_record(
            metric=HEADLINE_STATIC_FIELDS["metric"],
            topic=HEADLINE_STATIC_FIELDS["topic"],
            theme=HEADLINE_STATIC_FIELDS["theme"],
            sub_theme=HEADLINE_STATIC_FIELDS["sub_theme"],
        )
        payload = {
            **self.extra_payload_fields,
            "chart_type": "stacked_bar",
            "x_axis": "age",
            "y_axis": "metric",
            "secondary_category": "sex",
            "static_fields": HEADLINE_STATIC_FIELDS,
            "segments": [
                {"secondary_field_value": "f", "label": "Female"},
                {"secondary_field_value": "m", "label": "Male"},
            ],
        }

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "primary_field_values" in response.data

    def test_returns_bad_request_when_butterfly_chart_has_wrong_segment_count(
        self,
    ):
        """
        Given a dual-category butterfly chart payload with only 1 segment
        When the dual-category endpoint is called
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `segments` field
        """
        # Given
        client = APIClient()
        CoreHeadlineFactory.create_record(
            metric=HEADLINE_STATIC_FIELDS["metric"],
            topic=HEADLINE_STATIC_FIELDS["topic"],
            theme=HEADLINE_STATIC_FIELDS["theme"],
            sub_theme=HEADLINE_STATIC_FIELDS["sub_theme"],
        )
        payload = {
            **self.extra_payload_fields,
            "chart_type": "butterfly",
            "x_axis": "metric",
            "y_axis": "age",
            "primary_field_values": ["default"],
            "secondary_category": "sex",
            "static_fields": HEADLINE_STATIC_FIELDS,
            "segments": [
                {"secondary_field_value": "f", "label": "Female"},
            ],
        }

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "segments" in response.data

    def test_returns_bad_request_when_stacked_bar_chart_has_metric_x_axis(
        self,
    ):
        """
        Given a dual-category stacked_bar chart payload with `x_axis` set to `metric`
        When the dual-category endpoint is called
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `x_axis` field
        """
        # Given
        client = APIClient()
        CoreHeadlineFactory.create_record(
            metric=HEADLINE_STATIC_FIELDS["metric"],
            topic=HEADLINE_STATIC_FIELDS["topic"],
            theme=HEADLINE_STATIC_FIELDS["theme"],
            sub_theme=HEADLINE_STATIC_FIELDS["sub_theme"],
        )
        payload = {
            **self.extra_payload_fields,
            "chart_type": "stacked_bar",
            "x_axis": "metric",
            "y_axis": "age",
            "primary_field_values": ["default"],
            "secondary_category": "sex",
            "static_fields": HEADLINE_STATIC_FIELDS,
            "segments": [
                {"secondary_field_value": "f", "label": "Female"},
                {"secondary_field_value": "m", "label": "Male"},
            ],
        }

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "x_axis" in response.data

    def test_returns_bad_request_when_butterfly_chart_has_metric_y_axis(
        self,
    ):
        """
        Given a dual-category butterfly chart payload with `y_axis` set to `metric`
        When the dual-category endpoint is called
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `y_axis` field
        """
        # Given
        client = APIClient()
        CoreHeadlineFactory.create_record(
            metric=HEADLINE_STATIC_FIELDS["metric"],
            topic=HEADLINE_STATIC_FIELDS["topic"],
            theme=HEADLINE_STATIC_FIELDS["theme"],
            sub_theme=HEADLINE_STATIC_FIELDS["sub_theme"],
        )
        payload = {
            **self.extra_payload_fields,
            "chart_type": "butterfly",
            "x_axis": "age",
            "y_axis": "metric",
            "primary_field_values": ["default"],
            "secondary_category": "sex",
            "static_fields": HEADLINE_STATIC_FIELDS,
            "segments": [
                {"secondary_field_value": "f", "label": "Female"},
                {"secondary_field_value": "m", "label": "Male"},
            ],
        }

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "y_axis" in response.data
