from django.db.models import ProtectedError
from rest_framework import generics, permissions, serializers, status
from rest_framework.response import Response

from apps.accounts.permissions import IsAdminRole
from apps.calendar.models import CalendarEvent, Facility
from apps.notifications.services import record_audit


class FacilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Facility
        fields = ["id", "name", "code", "is_active"]


class CalendarEventSerializer(serializers.ModelSerializer):
    date = serializers.DateField(source="start_date")
    endDate = serializers.DateField(source="end_date", required=False, allow_null=True)
    startTime = serializers.CharField(source="start_time")
    endTime = serializers.CharField(source="end_time")
    type = serializers.CharField(source="event_type")
    letterId = serializers.CharField(source="letter.slug", read_only=True, default=None)
    orgId = serializers.CharField(source="org.slug", read_only=True, default=None)

    class Meta:
        model = CalendarEvent
        fields = [
            "id",
            "title",
            "date",
            "endDate",
            "startTime",
            "endTime",
            "place",
            "type",
            "approved",
            "letterId",
            "orgId",
        ]


class FacilityListCreateView(generics.ListCreateAPIView):
    serializer_class = FacilitySerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAdminRole()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        include_inactive = self.request.query_params.get("all") == "true"
        qs = Facility.objects.order_by("id")
        if not include_inactive:
            qs = qs.filter(is_active=True)
        return qs

    def perform_create(self, serializer):
        fac = serializer.save()
        record_audit(self.request.user, None, "CREATE_FACILITY", "Facility", str(fac.id), {"name": fac.name}, self.request)


class FacilityDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = FacilitySerializer
    queryset = Facility.objects.all()

    def get_permissions(self):
        if self.request.method in ("PUT", "PATCH", "DELETE"):
            return [IsAdminRole()]
        return [permissions.IsAuthenticated()]

    def perform_update(self, serializer):
        fac = serializer.save()
        record_audit(self.request.user, None, "UPDATE_FACILITY", "Facility", str(fac.id), {"name": fac.name}, self.request)

    def destroy(self, request, *args, **kwargs):
        fac = self.get_object()
        if fac.bookings.exists():
            return Response(
                {"detail": "Fasilitas memiliki riwayat peminjaman. Nonaktifkan fasilitas sebagai gantinya."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            fid = fac.id
            fac.delete()
            record_audit(request.user, None, "DELETE_FACILITY", "Facility", str(fid), {}, request)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except ProtectedError:
            return Response(
                {"detail": "Fasilitas masih direferensikan oleh peminjaman surat."},
                status=status.HTTP_400_BAD_REQUEST,
            )


class CalendarEventListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CalendarEventSerializer
    queryset = CalendarEvent.objects.filter(approved=True).select_related("letter", "org").order_by("start_date")
