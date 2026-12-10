from unittest.mock import MagicMock, patch
from django.test import RequestFactory, TestCase
from django.utils.safestring import SafeData
from django import forms
from html import unescape

from cms.auth_content.models.permission_sets import PermissionSet
from cms.auth_content.wagtail_hooks import (
    NoEditPermissionPolicy,
    PermissionSetCreateView,
    PermissionSetViewSet,
    AuthGroup,
    UserIndexView,
    register_auth_viewset,
)


class TestWagtailHooks(TestCase):
    def test_register_auth_viewset(self):
        result = register_auth_viewset()
        assert result.menu_label == AuthGroup.menu_label
        assert result.menu_icon == AuthGroup.menu_icon
        assert result.menu_order == AuthGroup.menu_order
        assert len(result.items) == 3


class TestUserIndexView(TestCase):
    def test_header_more_buttons(self):
        view = UserIndexView()
        assert len(view.header_more_buttons) == 1
        assert view.header_more_buttons[0].label == "Export to CSV"
        assert view.header_more_buttons[0].url == "/cms-admin/user/export-csv/"


class TestPermissionSetDetailsProperty(TestCase):

    def test_single_value_no_pipe(self):
        permission_set = PermissionSet(name="test 1")
        self.assertEqual(permission_set.permission_set_details, "test 1")

    def test_pipe_separated_values_split_to_newlines(self):
        permission_set = PermissionSet(name="Name One|Name Two|Name Three")
        self.assertEqual(
            permission_set.permission_set_details, "Name One<br>Name Two<br>Name Three"
        )

    def test_whitespace_around_pipes_is_stripped(self):
        permission_set = PermissionSet(name="Name One | Name Two")
        self.assertEqual(permission_set.permission_set_details, "Name One<br>Name Two")

    def test_empty_string(self):
        permission_set = PermissionSet(name="")
        self.assertEqual(permission_set.permission_set_details, "")

    def test_output_is_marked_safe(self):
        permission_set = PermissionSet(name="Name One|Name Two")
        self.assertIsInstance(permission_set.permission_set_details, SafeData)


class TestNoEditPermissionPolicy(TestCase):

    def setUp(self):
        self.policy = NoEditPermissionPolicy(PermissionSet)
        self.user = MagicMock()
        self.instance = PermissionSet(name="Test")

    def test_change_permission_denied(self):
        self.assertFalse(self.policy.user_has_permission(self.user, "change"))

    @patch("wagtail.permission_policies.ModelPermissionPolicy.user_has_permission")
    def test_user_has_permission_calls_super(self, spy_user_has_permissions: MagicMock):
        spy_user_has_permissions.return_value = "parent_response"
        result = self.policy.user_has_permission(self.user, "view")

        spy_user_has_permissions.assert_called_once_with(self.user, "view")
        assert result == "parent_response"

    def test_change_permission_denied_for_instance(self):
        self.assertFalse(
            self.policy.user_has_permission_for_instance(
                self.user, "change", self.instance
            )
        )

    @patch(
        "wagtail.permission_policies.ModelPermissionPolicy.user_has_permission_for_instance"
    )
    def test_user_has_permission_for_instance_calls_super(
        self, spy_user_has_permissions_for_instance: MagicMock
    ):
        spy_user_has_permissions_for_instance.return_value = "parent_response"
        result = self.policy.user_has_permission_for_instance(
            self.user, "view", self.instance
        )

        spy_user_has_permissions_for_instance.assert_called_once_with(
            self.user, "view", self.instance
        )
        assert result == "parent_response"


class TestPermissionSetViewSet(TestCase):

    def setUp(self):
        self.viewset = PermissionSetViewSet()

    def test_inspect_view_fields_contains_permission_set_details(self):
        self.assertIn("permission_set_details", self.viewset.inspect_view_fields)

    def test_permission_policy_is_no_edit_policy(self):
        self.assertIsInstance(self.viewset.permission_policy, NoEditPermissionPolicy)

    def test_change_permission_denied_via_viewset_policy(self):
        user = MagicMock()
        self.assertFalse(
            self.viewset.permission_policy.user_has_permission(user, "change")
        )

    def test_add_view_uses_permission_set_create_view(self):
        # Ensure permission set creation uses our custom validation summary.
        self.assertIs(self.viewset.add_view_class, PermissionSetCreateView)


class TestPermissionSetCreateView(TestCase):
    def test_error_summary_includes_required_fields_and_duplicate_name(self):
        # Use a small form to test how errors are displayed without
        # involving permission set model validation or database queries.
        class TestForm(forms.Form):
            topic = forms.CharField(label="Topic")
            metric = forms.CharField(label="Metric")

        for duplicate_name in (False, True):
            with self.subTest(duplicate_name=duplicate_name):
                # Both scenarios contain missing required fields.
                form = TestForm(data={})
                self.assertFalse(form.is_valid())

                # Simulate the additional non-field error when the
                # permission set display name already exists.
                if duplicate_name:
                    form.add_error(
                        None,
                        'A permission set with the name "test1" already exists.',
                    )

                view = PermissionSetCreateView()
                view.request = RequestFactory().post(
                    "/cms-admin/permissionset/new/",
                    HTTP_ACCEPT="text/html",
                )
                view.produced_error_message = (
                    "The permission set could not be created due to errors."
                )

                # Mock notification delivery and the parent response
                # so we can inspect the summary without rendering the CMS.
                with (
                    patch(
                        "wagtail.admin.views.generic.models.CreateView.form_invalid"
                    ) as parent_invalid,
                    patch(
                        "cms.auth_content.wagtail_hooks.django_messages.error"
                    ) as add_error,
                    patch(
                        "cms.auth_content.wagtail_hooks.wagtail_messages.render",
                        return_value="Rendered error summary",
                    ) as render_message,
                ):
                    response = view.form_invalid(form)

                # Required fields must appear in both scenarios.
                detail = unescape(str(render_message.call_args.kwargs["detail"]))
                self.assertIn("Topic: This field is required.", detail)
                self.assertIn("Metric: This field is required.", detail)

                # Duplicate-name errors must appear when applicable.
                self.assertEqual(
                    'A permission set with the name "test1" already exists.' in detail,
                    duplicate_name,
                )

                # The error list should retain the spacing before the button.
                self.assertIn("padding-bottom: 12px", detail)

                # Only one custom notification should be sent.
                add_error.assert_called_once_with(
                    view.request, "Rendered error summary"
                )

                # Clear the message so Wagtail does not add a second banner.
                self.assertIsNone(view.produced_error_message)
                parent_invalid.assert_called_once_with(form)
                self.assertIs(response, parent_invalid.return_value)
