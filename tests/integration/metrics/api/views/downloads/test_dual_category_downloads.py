import datetime
from http import HTTPStatus

import pytest
from rest_framework.response import Response
from rest_framework.test import APIClient

from metrics.data.models.core_models import CoreHeadline, CoreTimeSeries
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


@pytest.mark.django_db
class TestDualCategoryView:
    @property
    def path(self) -> str:
        return "/api/downloads/dual-category/v1/"

    def test_headline_x_dominant_and_y_dominant_produce_same_result(
        self,
        core_headline_example: CoreHeadline,
        user_global_access,
    ):
        """
        Given two valid dual-category timeseries payload for x and y charts
        The download output should be equal to each other.
        Enough tests cover x dominant dual category chart, this ensures y dominant charts don't differ

        Y dominant payload flips the x/yaxis. X becomes the metric
        Butterfly only supports Headline for now
        """

        # Given
        client = APIClient()
        if not core_headline_example.is_public:
            client.force_authenticate(user=user_global_access, token="token")

        CoreHeadlineFactory.create_record(
            metric_value=123.0000,
            metric=core_headline_example.metric.name,
            theme=core_headline_example.metric.metric_group.topic.sub_theme.theme.name,
            sub_theme=core_headline_example.metric.metric_group.topic.sub_theme.name,
            topic=core_headline_example.metric.metric_group.topic.name,
            geography="England",
            geography_type="Nation",
            geography_code="E92000001",
            age="default",
            stratum="default",
            sex="m",
            refresh_date=core_headline_example.refresh_date,
            period_start=core_headline_example.period_start,
            period_end=core_headline_example.period_end,
        )

        x_payload = {
            "file_format": "csv",
            "x_axis": "age",
            "y_axis": "metric",
            "primary_field_values": [
                "default",
            ],
            "chart_type": "stacked_bar",
            "static_fields": {
                "date_from": "2000-01-01",
                "date_to": datetime.date.today(),
                "metric": core_headline_example.metric.name,
                "topic": core_headline_example.metric.metric_group.topic.name,
                "sub_theme": core_headline_example.metric.metric_group.topic.sub_theme.name,
                "theme": core_headline_example.metric.metric_group.topic.sub_theme.theme.name,
                "geography": core_headline_example.geography.name,
                "geography_type": core_headline_example.geography.geography_type.name,
            },
            "secondary_category": "sex",
            "segments": [
                {
                    "secondary_field_value": "f",
                    "label": "0 to 4 years female",
                },
                {
                    "secondary_field_value": "m",
                    "label": "0 to 4 years male",
                },
            ],
        }

        y_payload = x_payload.copy()
        y_payload["chart_type"] = "butterfly"
        y_payload["x_axis"] = "metric"
        y_payload["y_axis"] = "age"

        assert x_payload != y_payload

        # When
        x_response: Response = client.post(
            path=self.path, data=x_payload, format="json"
        )

        y_response: Response = client.post(
            path=self.path, data=y_payload, format="json"
        )

        assert x_response.status_code == HTTPStatus.OK
        assert y_response.status_code == HTTPStatus.OK

        assert x_response.content == y_response.content


@pytest.mark.django_db
class TestDualCategoryDownloadsViewBadRequests:
    @property
    def path(self) -> str:
        return "/api/downloads/dual-category/v1/"

    def test_returns_bad_request_when_primary_field_values_provided_for_timeseries_data(
        self,
    ):
        """
        Given a dual-category timeseries payload with `primary_field_values` set
        When the dual-category downloads endpoint is called
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `primary_field_values` field
        """
        # Given
        client = APIClient()
        core_timeseries: CoreTimeSeries = CoreTimeSeriesFactory.create_record()
        metric = core_timeseries.metric

        payload = {
            "file_format": "json",
            "x_axis": "date",
            "y_axis": "metric",
            "primary_field_values": ["all"],
            "secondary_category": "age",
            "static_fields": {
                "theme": metric.topic.sub_theme.theme.name,
                "sub_theme": metric.topic.sub_theme.name,
                "topic": metric.topic.name,
                "metric": metric.name,
                "geography": core_timeseries.geography.name,
                "geography_type": core_timeseries.geography.geography_type.name,
                "date_from": "2000-01-01",
                "date_to": datetime.date.today(),
            },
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
        When the dual-category downloads endpoint is called
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `x_axis` field
        """
        # Given
        client = APIClient()
        core_timeseries: CoreTimeSeries = CoreTimeSeriesFactory.create_record()
        metric = core_timeseries.metric

        payload = {
            "file_format": "json",
            "x_axis": "age",
            "y_axis": "metric",
            "secondary_category": "age",
            "static_fields": {
                "theme": metric.topic.sub_theme.theme.name,
                "sub_theme": metric.topic.sub_theme.name,
                "topic": metric.topic.name,
                "metric": metric.name,
                "geography": core_timeseries.geography.name,
                "geography_type": core_timeseries.geography.geography_type.name,
                "date_from": "2000-01-01",
                "date_to": datetime.date.today(),
            },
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
        When the dual-category downloads endpoint is called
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
            "file_format": "json",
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
        When the dual-category downloads endpoint is called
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
            "file_format": "json",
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
        When the dual-category downloads endpoint is called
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
            "file_format": "json",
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
        When the dual-category downloads endpoint is called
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
            "file_format": "json",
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
