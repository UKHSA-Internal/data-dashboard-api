import copy
from http import HTTPStatus

import pytest
from django.contrib.auth.models import User
from rest_framework.response import Response
from rest_framework.test import APIClient

from metrics.api.views.charts.dual_category_charts import (
    EXAMPLE_DUAL_CATEGORY_CHART_REQUEST_PAYLOAD,
)
from tests.factories.metrics.headline import CoreHeadlineFactory
from tests.factories.metrics.time_series import CoreTimeSeriesFactory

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


class TestChartsView:
    @property
    def path(self) -> str:
        return "/api/charts/dual-category/v1"

    @pytest.mark.parametrize(
        "query_params,response_header",
        [
            ({}, "application/json"),
            ({"preview": False}, "application/json"),
            ({"preview": True}, "image/svg"),
        ],
    )
    @pytest.mark.django_db
    def test_returns_correct_response_for_timeseries_chart(
        self,
        query_params: dict[str, bool],
        response_header: str,
        admin_user: User,
    ):
        """
        Given a valid payload to create a timeseries dual-category chart
        When the `POST /api/charts/dual-category/v1/` endpoint is hit
            with the given preview query params
        Then an HTTP 200 OK response is returned
        """
        # Given
        client = APIClient()
        client.force_authenticate(user=admin_user)
        valid_payload = EXAMPLE_DUAL_CATEGORY_CHART_REQUEST_PAYLOAD
        static_fields = valid_payload["static_fields"]

        for age in ("00-04", "05-11"):
            CoreTimeSeriesFactory.create_record(
                topic_name=static_fields["topic"],
                metric_name=static_fields["metric"],
                stratum_name=static_fields["stratum"],
                age_name=age,
                geography_name=static_fields["geography"],
                geography_type_name=static_fields["geography_type"],
                sex=static_fields["sex"],
                date=static_fields["date_from"],
                metric_value=100,
            )

        # When
        response: Response = client.post(
            path=self.path,
            query_params=query_params,
            data=valid_payload,
            format="json",
        )

        # Then
        assert response.status_code == HTTPStatus.OK
        assert response.headers["Content-Type"] == response_header

    @pytest.mark.django_db
    def test_handles_missing_dates_for_timeseries_chart(
        self,
        admin_user: User,
    ):
        """
        Given a valid payload to create a timeseries dual-category chart
        When the `POST /api/charts/dual-category/v1/` endpoint is hit
            with the given preview query params
        Then an HTTP 200 OK response is returned
        """
        # Given
        client = APIClient()
        client.force_authenticate(user=admin_user)
        static_fields = EXAMPLE_DUAL_CATEGORY_CHART_REQUEST_PAYLOAD["static_fields"]
        valid_payload = copy.deepcopy(EXAMPLE_DUAL_CATEGORY_CHART_REQUEST_PAYLOAD)

        for age in ("00-04", "05-11"):
            CoreTimeSeriesFactory.create_record(
                topic_name=static_fields["topic"],
                metric_name=static_fields["metric"],
                stratum_name=static_fields["stratum"],
                age_name=age,
                geography_name=static_fields["geography"],
                geography_type_name=static_fields["geography_type"],
                sex=static_fields["sex"],
                date=static_fields["date_from"],
                metric_value=100,
            )

        valid_payload["static_fields"]["date_from"] = None
        valid_payload["static_fields"]["date_to"] = None
        # When
        response: Response = client.post(
            path=self.path,
            query_params={},
            data=valid_payload,
            format="json",
        )

        # Then
        assert response.status_code == HTTPStatus.OK


class TestChartsViewBadRequests:
    @property
    def path(self) -> str:
        return "/api/charts/dual-category/v1"

    @pytest.mark.django_db
    def test_returns_bad_request_when_primary_field_values_provided_for_timeseries_data(
        self,
        admin_user: User,
    ):
        """
        Given a dual-category timeseries payload with `primary_field_values` set
        When the `POST /api/charts/dual-category/v1` endpoint is hit
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `primary_field_values` field
        """
        # Given
        client = APIClient()
        client.force_authenticate(user=admin_user)
        payload = copy.deepcopy(EXAMPLE_DUAL_CATEGORY_CHART_REQUEST_PAYLOAD)
        static_fields = payload["static_fields"]

        for age in ("00-04", "05-11"):
            CoreTimeSeriesFactory.create_record(
                topic_name=static_fields["topic"],
                metric_name=static_fields["metric"],
                stratum_name=static_fields["stratum"],
                age_name=age,
                geography_name=static_fields["geography"],
                geography_type_name=static_fields["geography_type"],
                sex=static_fields["sex"],
                date=static_fields["date_from"],
            )

        payload["primary_field_values"] = ["00-04"]

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "primary_field_values" in response.data

    @pytest.mark.django_db
    def test_returns_bad_request_when_x_axis_is_not_date_for_timeseries_data(
        self,
        admin_user: User,
    ):
        """
        Given a dual-category timeseries payload with a non-`date` `x_axis`
        When the `POST /api/charts/dual-category/v1` endpoint is hit
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `x_axis` field
        """
        # Given
        client = APIClient()
        client.force_authenticate(user=admin_user)
        payload = copy.deepcopy(EXAMPLE_DUAL_CATEGORY_CHART_REQUEST_PAYLOAD)
        static_fields = payload["static_fields"]

        for age in ("00-04", "05-11"):
            CoreTimeSeriesFactory.create_record(
                topic_name=static_fields["topic"],
                metric_name=static_fields["metric"],
                stratum_name=static_fields["stratum"],
                age_name=age,
                geography_name=static_fields["geography"],
                geography_type_name=static_fields["geography_type"],
                sex=static_fields["sex"],
                date=static_fields["date_from"],
            )

        payload["x_axis"] = "age"

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "x_axis" in response.data

    @pytest.mark.django_db
    def test_returns_bad_request_when_primary_field_values_missing_for_headline_data(
        self,
        admin_user: User,
    ):
        """
        Given a dual-category headline payload without `primary_field_values`
        When the `POST /api/charts/dual-category/v1` endpoint is hit
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `primary_field_values` field
        """
        # Given
        client = APIClient()
        client.force_authenticate(user=admin_user)
        CoreHeadlineFactory.create_record(
            metric=HEADLINE_STATIC_FIELDS["metric"],
            topic=HEADLINE_STATIC_FIELDS["topic"],
            theme=HEADLINE_STATIC_FIELDS["theme"],
            sub_theme=HEADLINE_STATIC_FIELDS["sub_theme"],
        )
        payload = {
            "file_format": "svg",
            "chart_type": "stacked_bar",
            "x_axis": "age",
            "y_axis": "metric",
            "secondary_category": "sex",
            "static_fields": HEADLINE_STATIC_FIELDS,
            "segments": [
                {
                    "secondary_field_value": "f",
                    "colour": "COLOUR_1_DARK_BLUE",
                    "label": "Female",
                },
                {
                    "secondary_field_value": "m",
                    "colour": "COLOUR_3_DARK_PINK",
                    "label": "Male",
                },
            ],
        }

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "primary_field_values" in response.data

    @pytest.mark.django_db
    def test_returns_bad_request_when_butterfly_chart_has_wrong_segment_count(
        self,
        admin_user: User,
    ):
        """
        Given a dual-category butterfly chart payload with only 1 segment
        When the `POST /api/charts/dual-category/v1` endpoint is hit
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `segments` field
        """
        # Given
        client = APIClient()
        client.force_authenticate(user=admin_user)
        CoreHeadlineFactory.create_record(
            metric=HEADLINE_STATIC_FIELDS["metric"],
            topic=HEADLINE_STATIC_FIELDS["topic"],
            theme=HEADLINE_STATIC_FIELDS["theme"],
            sub_theme=HEADLINE_STATIC_FIELDS["sub_theme"],
        )
        payload = {
            "file_format": "svg",
            "chart_type": "butterfly",
            "x_axis": "metric",
            "y_axis": "age",
            "primary_field_values": ["default"],
            "secondary_category": "sex",
            "static_fields": HEADLINE_STATIC_FIELDS,
            "segments": [
                {
                    "secondary_field_value": "f",
                    "colour": "COLOUR_1_DARK_BLUE",
                    "label": "Female",
                },
            ],
        }

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "segments" in response.data

    @pytest.mark.django_db
    def test_returns_bad_request_when_stacked_bar_chart_has_metric_x_axis(
        self,
        admin_user: User,
    ):
        """
        Given a dual-category stacked_bar chart payload with `x_axis` set to `metric`
        When the `POST /api/charts/dual-category/v1` endpoint is hit
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `x_axis` field
        """
        # Given
        client = APIClient()
        client.force_authenticate(user=admin_user)
        CoreHeadlineFactory.create_record(
            metric=HEADLINE_STATIC_FIELDS["metric"],
            topic=HEADLINE_STATIC_FIELDS["topic"],
            theme=HEADLINE_STATIC_FIELDS["theme"],
            sub_theme=HEADLINE_STATIC_FIELDS["sub_theme"],
        )
        payload = {
            "file_format": "svg",
            "chart_type": "stacked_bar",
            "x_axis": "metric",
            "y_axis": "age",
            "primary_field_values": ["default"],
            "secondary_category": "sex",
            "static_fields": HEADLINE_STATIC_FIELDS,
            "segments": [
                {
                    "secondary_field_value": "f",
                    "colour": "COLOUR_1_DARK_BLUE",
                    "label": "Female",
                },
                {
                    "secondary_field_value": "m",
                    "colour": "COLOUR_3_DARK_PINK",
                    "label": "Male",
                },
            ],
        }

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "x_axis" in response.data

    @pytest.mark.django_db
    def test_returns_bad_request_when_butterfly_chart_has_metric_y_axis(
        self,
        admin_user: User,
    ):
        """
        Given a dual-category butterfly chart payload with `y_axis` set to `metric`
        When the `POST /api/charts/dual-category/v1` endpoint is hit
        Then an HTTP 400 BAD REQUEST response is returned
            flagging the `y_axis` field
        """
        # Given
        client = APIClient()
        client.force_authenticate(user=admin_user)
        CoreHeadlineFactory.create_record(
            metric=HEADLINE_STATIC_FIELDS["metric"],
            topic=HEADLINE_STATIC_FIELDS["topic"],
            theme=HEADLINE_STATIC_FIELDS["theme"],
            sub_theme=HEADLINE_STATIC_FIELDS["sub_theme"],
        )
        payload = {
            "file_format": "svg",
            "chart_type": "butterfly",
            "x_axis": "age",
            "y_axis": "metric",
            "primary_field_values": ["default"],
            "secondary_category": "sex",
            "static_fields": HEADLINE_STATIC_FIELDS,
            "segments": [
                {
                    "secondary_field_value": "f",
                    "colour": "COLOUR_1_DARK_BLUE",
                    "label": "Female",
                },
                {
                    "secondary_field_value": "m",
                    "colour": "COLOUR_3_DARK_PINK",
                    "label": "Male",
                },
            ],
        }

        # When
        response: Response = client.post(path=self.path, data=payload, format="json")

        # Then
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "y_axis" in response.data
