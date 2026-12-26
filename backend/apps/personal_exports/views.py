from datetime import timedelta
from urllib.parse import urlencode

from django.core.signing import BadSignature, TimestampSigner
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from kombu.exceptions import OperationalError
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.exceptions import APIException, NotFound
from rest_framework.response import Response

from apps.identity.views import CSRF_HEADER, ErrorDetailSerializer

from .models import PersonalExport
from .tasks import generate_personal_export


EXPORT_RETENTION = timedelta(hours=24)
DOWNLOAD_LINK_TTL = timedelta(minutes=10)
DOWNLOAD_SIGNING_SALT = "climbapp.personal_exports.download"


class PersonalExportSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    status = serializers.ChoiceField(choices=PersonalExport.Status.choices)
    download_url = serializers.CharField(
        allow_null=True,
        help_text="Relative download URL when ready. Valid for up to 10 minutes.",
    )


class ExportUnavailable(APIException):
    status_code = 503
    default_detail = "Personal exports are temporarily unavailable."


@extend_schema(
    summary="Request a personal data export",
    parameters=[
        CSRF_HEADER,
        OpenApiParameter("Location", str, OpenApiParameter.HEADER, response=[202]),
    ],
    request=None,
    responses={
        202: PersonalExportSerializer,
        401: ErrorDetailSerializer,
        403: ErrorDetailSerializer,
        503: ErrorDetailSerializer,
    },
)
@never_cache
@api_view(["POST"])
def request_export(request):
    job = PersonalExport.objects.create(
        owner=request.user,
        expires_at=timezone.now() + EXPORT_RETENTION,
    )

    def enqueue() -> None:
        try:
            generate_personal_export.delay(str(job.pk))
        except OperationalError as exc:
            PersonalExport.objects.filter(pk=job.pk, status=PersonalExport.Status.PENDING).delete()
            raise ExportUnavailable() from exc

    transaction.on_commit(enqueue)
    return Response(
        PersonalExportSerializer(job).data,
        status=202,
        headers={"Location": reverse("personal-export-status", args=[job.pk])},
    )


@extend_schema(
    summary="Check an export and obtain a fresh download URL when ready",
    responses={200: PersonalExportSerializer, 401: ErrorDetailSerializer, 404: ErrorDetailSerializer},
)
@never_cache
@api_view(["GET"])
def export_status(request, export_id):
    job = get_object_or_404(
        PersonalExport.objects.defer("content"),
        pk=export_id,
        owner=request.user,
        expires_at__gt=timezone.now(),
    )
    download_url = None
    if job.status == PersonalExport.Status.READY:
        path = reverse("personal-export-download", args=[export_id])
        token = TimestampSigner(salt=DOWNLOAD_SIGNING_SALT).sign(str(export_id))
        download_url = f"{path}?{urlencode({'token': token})}"
    return Response(PersonalExportSerializer({
        "id": job.pk,
        "status": job.status,
        "download_url": download_url,
    }).data)


@extend_schema(
    summary="Download the personal data export as a JSON attachment",
    parameters=[
        OpenApiParameter("token", str, OpenApiParameter.QUERY, required=True),
        OpenApiParameter("Content-Disposition", str, OpenApiParameter.HEADER, response=[200]),
    ],
    responses={
        (200, "application/json"): OpenApiTypes.BINARY,
        401: ErrorDetailSerializer,
        404: ErrorDetailSerializer,
    },
)
@never_cache
@api_view(["GET"])
def download_export(request, export_id):
    try:
        signed_id = TimestampSigner(salt=DOWNLOAD_SIGNING_SALT).unsign(
            request.query_params.get("token", ""), max_age=DOWNLOAD_LINK_TTL
        )
    except BadSignature:
        raise NotFound() from None
    if signed_id != str(export_id):
        raise NotFound()

    job = get_object_or_404(
        PersonalExport,
        pk=export_id,
        owner=request.user,
        status=PersonalExport.Status.READY,
        expires_at__gt=timezone.now(),
    )
    return HttpResponse(
        job.content,
        content_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="climbapp-personal-data.json"'},
    )
