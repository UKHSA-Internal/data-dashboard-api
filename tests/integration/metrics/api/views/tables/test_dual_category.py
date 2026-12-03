import datetime
from http import HTTPStatus

import pytest
from rest_framework.response import Response
from rest_framework.test import APIClient

from metrics.data.models.core_models import CoreTimeSeries, CoreHeadline
from tests.factories.metrics.headline import CoreHeadlineFactory

HEADLINE_STATIC_FIELDS = {
    "theme": "infectious_disease",
    "sub_theme": "respiratory",
    "topic": "COVID-19",
    "metric": "COVID-19_headline_positivity_latest",
    "stratum": "default",
    "age": "all",
    "geography": "England",
    "geography_type": "Nation",
    "sex": "all",
    "date_from": "2000-01-01",
    "date_to": "2023-01-07",
}


@pytest.mark.django_db
class TestDualCategoryTablesView:
    @property
    def path(self) -> str:
        return "/api/tables/dual-category/v1/"

    def test_timeseries_plot(
        self,
        core_timeseries_example: list[CoreTimeSeries],
    ):
        """
        Given a valid dual-category timeseries payload
        When the dual-category tables endpoint is called
        Then the response groups values by date with segment labels
        """

        # Given
        client = APIClient()
        core_timeseries: CoreTimeSeries = core_timeseries_example[0]
        latest_timeseries: CoreTimeSeries = core_timeseries_example[-1]
        theme: str = core_timeseries.metric.metric_group.topic.sub_theme.theme.name
        sub_theme: str = core_timeseries.metric.metric_group.topic.sub_theme.name
        topic: str = core_timeseries.metric.metric_group.topic.name
        metric: str = core_timeseries.metric.name
        geography: str = core_timeseries.geography.name
        geography_type: str = core_timeseries.geography.geography_type.name

        valid_payload = {
            "x_axis": "date",
            "y_axis": "metric",
            "static_fields": {
                "date_from": "2000-01-01",
                "date_to": datetime.date.today(),
                "metric": metric,
                "topic": topic,
                "sub_theme": sub_theme,
                "theme": theme,
                "geography": geography,
                "geography_type": geography_type,
            },
            "secondary_category": "age",
            "segments": [
                {
                    "secondary_field_value": "all",
                    "label": "All ages",
                },
            ],
        }

        # When
        response: Response = client.post(
            path=self.path, data=valid_payload, format="json"
        )

        # Then
        assert response.status_code == HTTPStatus.OK
        assert response.data[0]["reference"] == latest_timeseries.date.isoformat()
        assert response.data[0]["values"] == [
            {
                "label": "All ages",
                "value": "123.0000",
                "in_reporting_delay_period": False,
            }
        ]

    def test_headline_plot(
        self, core_headline_example: CoreHeadline, user_global_access, chart_setup
    ):
        """
        Given a valid dual-category headline payload
        When the dual-category tables endpoint is called
        Then the response groups values by primary axis with segment labels
        """
        # Given
        client = APIClient()
        theme: str = (
            core_headline_example.metric.metric_group.topic.sub_theme.theme.name
        )
        sub_theme: str = core_headline_example.metric.metric_group.topic.sub_theme.name
        if not core_headline_example.is_public:
            client.force_authenticate(user=user_global_access, token="token")

        topic: str = core_headline_example.metric.metric_group.topic.name
        metric: str = core_headline_example.metric.name
        geography: str = core_headline_example.geography.name
        geography_type: str = core_headline_example.geography.geography_type.name

        CoreHeadlineFactory.create_record(
            metric_value=123.0000,
            metric=metric,
            theme=theme,
            sub_theme=sub_theme,
            topic=topic,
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

        valid_payload = {
            "x_axis": chart_setup["x_axis"],
            "y_axis": chart_setup["y_axis"],
            "primary_field_values": [
                "default",
            ],
            "chart_type": chart_setup["chart_type"],
            "static_fields": {
                "date_from": "2000-01-01",
                "date_to": datetime.date.today(),
                "metric": metric,
                "topic": topic,
                "sub_theme": sub_theme,
                "theme": theme,
                "geography": geography,
                "geography_type": geography_type,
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

        expected_response = [
            {
                "reference": "default",
                "values": [
                    {
                        "label": "0 to 4 years female",
                        "value": "123.0000",
                        "in_reporting_delay_period": False,
                    },
                    {
                        "label": "0 to 4 years male",
                        "value": "123.0000",
                        "in_reporting_delay_period": False,
                    },
                ],
            }
        ]

        # When
        response: Response = client.post(
            path=self.path, data=valid_payload, format="json"
        )

        # Then
        assert response.status_code == HTTPStatus.OK
        assert expected_response == response.data


@pytest.mark.django_db
class TestDualCategoryTablesViewBadRequests:
    @property
    def path(self) -> str:
        return "/api/tables/dual-category/v1/"

    def test_returns_bad_request_when_primary_field_values_provided_for_timeseries_data(
        self,
        core_timeseries_example: list[CoreTimeSeries],
    ):
        """
        Given a dual-category timeseries payload with `primary_field_values` set
        When the dual-category tables endpoint is called
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `primary_field_values` field
        """
        # Given
        client = APIClient()
        core_timeseries: CoreTimeSeries = core_timeseries_example[0]
        metric = core_timeseries.metric

        payload = {
            "x_axis": "date",
            "y_axis": "metric",
            "primary_field_values": ["all"],
            "static_fields": {
                "date_from": "2000-01-01",
                "date_to": datetime.date.today(),
                "metric": metric.name,
                "topic": metric.metric_group.topic.name,
                "sub_theme": metric.metric_group.topic.sub_theme.name,
                "theme": metric.metric_group.topic.sub_theme.theme.name,
                "geography": core_timeseries.geography.name,
                "geography_type": core_timeseries.geography.geography_type.name,
            },
            "secondary_category": "age",
            "segments": [{"secondary_field_value": "all", "label": "All ages"}],
        }

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "primary_field_values" in response.data

    def test_returns_bad_request_when_x_axis_is_not_date_for_timeseries_data(
        self,
        core_timeseries_example: list[CoreTimeSeries],
    ):
        """
        Given a dual-category timeseries payload with a non-`date` `x_axis`
        When the dual-category tables endpoint is called
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `x_axis` field
        """
        # Given
        client = APIClient()
        core_timeseries: CoreTimeSeries = core_timeseries_example[0]
        metric = core_timeseries.metric

        payload = {
            "x_axis": "age",
            "y_axis": "metric",
            "static_fields": {
                "date_from": "2000-01-01",
                "date_to": datetime.date.today(),
                "metric": metric.name,
                "topic": metric.metric_group.topic.name,
                "sub_theme": metric.metric_group.topic.sub_theme.name,
                "theme": metric.metric_group.topic.sub_theme.theme.name,
                "geography": core_timeseries.geography.name,
                "geography_type": core_timeseries.geography.geography_type.name,
            },
            "secondary_category": "age",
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
        When the dual-category tables endpoint is called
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
        When the dual-category tables endpoint is called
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
        When the dual-category tables endpoint is called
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
        When the dual-category tables endpoint is called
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
