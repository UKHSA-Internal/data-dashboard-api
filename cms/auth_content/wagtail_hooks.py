from django.contrib import messages as django_messages
from django.urls import path, reverse
from django.utils.functional import cached_property
from django.utils.html import format_html, format_html_join
from wagtail import hooks
from wagtail.admin import messages as wagtail_messages
from wagtail.admin.views.generic import CreateView, IndexView
from wagtail.admin.viewsets.model import (
    ModelPermissionPolicy,
    ModelViewSet,
    ModelViewSetGroup,
)
from wagtail.admin.widgets import Button

from cms.auth_content.models.api_application import APIApplication
from cms.auth_content.models.permission_sets import PermissionSet
from cms.auth_content.models.users import User
from cms.auth_content.views import export_user_permission_sets_csv


class NoEditPermissionPolicy(ModelPermissionPolicy):
    def user_has_permission(self, user, action):
        if action == "change":
            return False
        return super().user_has_permission(user, action)

    def user_has_permission_for_instance(self, user, action, instance):
        if action == "change":
            return False
        return super().user_has_permission_for_instance(user, action, instance)


class PermissionSetCreateView(CreateView):
    def form_invalid(self, form):
        """Display all permission set validation errors in the summary."""
        if (
            not self.expects_json_response
            and self.produced_error_message is not None
            and form.errors
        ):
            errors = (
                (
                    (
                        f"{form[field_name].label}: {error}"
                        if field_name in form.fields
                        else str(error)
                    ),
                )
                for field_name, field_errors in form.errors.items()
                for error in field_errors
            )

            detail = format_html(
                '<ul class="errorlist" style="padding-bottom: 12px;">{}</ul>',
                format_html_join("\n", "<li>{}</li>", errors),
            )

            django_messages.error(
                self.request,
                wagtail_messages.render(
                    self.produced_error_message,
                    buttons=None,
                    detail=detail,
                ),
            )

            # Prevent Wagtail from displaying a second error banner.
            self.produced_error_message = None

        return super().form_invalid(form)


class PermissionSetViewSet(ModelViewSet):
    model = PermissionSet
    menu_label = "Permission Sets"
    icon = "key"
    permission_policy = NoEditPermissionPolicy(PermissionSet)
    inspect_view_enabled = True
    inspect_view_fields = ["permission_set_details"]
    add_view_class = PermissionSetCreateView


class UserIndexView(IndexView):
    @cached_property
    def header_more_buttons(self):
        buttons = super().header_more_buttons
        buttons.append(
            Button(
                "Export to CSV",
                reverse("export_user_permission_sets_csv"),
            )
        )
        return buttons


class UserViewSet(ModelViewSet):
    model = User
    menu_label = "Users"
    icon = "user"

    index_view_class = UserIndexView


class APIApplicationViewSet(ModelViewSet):
    model = APIApplication
    menu_label = "API Applications"
    icon = "desktop"


class AuthGroup(ModelViewSetGroup):
    items = (PermissionSetViewSet, UserViewSet, APIApplicationViewSet)
    menu_label = "Auth"
    menu_icon = "lock"
    menu_order = 300


@hooks.register("register_admin_viewset")
def register_auth_viewset():
    return AuthGroup()


@hooks.register("register_admin_urls")
def register_user_export_url():
    return [
        path(
            "user/export-csv/",
            export_user_permission_sets_csv,
            name="export_user_permission_sets_csv",
        ),
    ]
