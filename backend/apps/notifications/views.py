from django.conf import settings
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import Role
from apps.accounts.permissions import IsAdminRole
from apps.notifications.models import EmailLog, Notification
from apps.notifications.tasks import send_email_log_task


class NotificationSerializer(serializers.ModelSerializer):
    letterId = serializers.CharField(source="letter.slug", read_only=True, default=None)
    read = serializers.BooleanField(source="is_read")
    at = serializers.DateTimeField(source="created_at")

    class Meta:
        model = Notification
        fields = ["id", "title", "message", "channels", "route_target", "letterId", "read", "at"]


class EmailLogSerializer(serializers.ModelSerializer):
    letterId = serializers.CharField(source="letter.slug", read_only=True, default=None)
    nomor = serializers.CharField(source="letter.nomor", read_only=True, default=None)

    class Meta:
        model = EmailLog
        fields = [
            "id",
            "idempotency_key",
            "letterId",
            "nomor",
            "recipient_email",
            "event_type",
            "subject",
            "status",
            "retry_count",
            "error_message",
            "sent_at",
            "created_at",
        ]


def _user_notif_qs(user):
    if user.role_code == Role.ADMIN:
        return Notification.objects.all()
    if user.role_code == Role.PEJABAT and user.official_id:
        return Notification.objects.filter(Q(recipient_user=user) | Q(recipient_official_id=user.official_id))
    return Notification.objects.filter(Q(recipient_user=user) | Q(recipient_org_id=user.org_id))


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return _user_notif_qs(self.request.user).select_related("letter").order_by("-created_at", "-id")


class NotificationReadView(APIView):
    def post(self, request, pk):
        notif = get_object_or_404(_user_notif_qs(request.user), pk=pk)
        notif.is_read = True
        notif.save(update_fields=["is_read"])
        return Response({"detail": "Ditandai sudah dibaca."})


class NotificationReadAllView(APIView):
    def post(self, request):
        _user_notif_qs(request.user).filter(is_read=False).update(is_read=True)
        return Response({"detail": "Semua notifikasi ditandai sudah dibaca."})


class EmailLogListView(generics.ListAPIView):
    serializer_class = EmailLogSerializer
    permission_classes = [IsAdminRole]
    queryset = EmailLog.objects.select_related("letter").order_by("-created_at", "-id")


class EmailLogRetryView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request, pk):
        log = get_object_or_404(EmailLog, pk=pk)
        if log.status == EmailLog.STATUS_SENT:
            return Response({"detail": "Email sudah berstatus SENT."}, status=status.HTTP_400_BAD_REQUEST)
        if getattr(settings, "CELERY_TASK_ALWAYS_EAGER", False):
            send_email_log_task(log.id)
        else:
            send_email_log_task.delay(log.id)
        log.refresh_from_db()
        return Response(EmailLogSerializer(log).data)
