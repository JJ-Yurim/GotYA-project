from django.db.models import Q
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import AllowAny

from cultures.models import CultureEvent
from cultures.pagination import CulturePagination
from cultures.serializers import CultureDetailSerializer, CultureListSerializer


def parse_boolean(value, parameter_name):
    normalized = value.strip().lower()
    if normalized in {"true", "1"}:
        return True
    if normalized in {"false", "0"}:
        return False
    raise ValidationError({parameter_name: "true, false, 1, 0 중 하나여야 합니다."})


class CultureListAPIView(ListAPIView):
    serializer_class = CultureListSerializer
    permission_classes = (AllowAny,)
    pagination_class = CulturePagination

    def get_queryset(self):
        queryset = CultureEvent.objects.select_related("content_item", "place")
        params = self.request.query_params
        search = params.get("search", "").strip()
        main_category = params.get("main_category", "").strip()
        sub_category = params.get("sub_category", "").strip()
        area = params.get("area", "").strip()
        sigungu = params.get("sigungu", "").strip()
        ongoing = params.get("ongoing")
        map_only = params.get("map_only")
        sort = params.get("sort", "ending")

        if search:
            queryset = queryset.filter(
                Q(content_item__title__icontains=search)
                | Q(place__place_name__icontains=search)
                | Q(place__address__icontains=search)
            )
        if main_category:
            queryset = queryset.filter(main_category__iexact=main_category)
        if sub_category:
            queryset = queryset.filter(sub_category__iexact=sub_category)
        if area:
            queryset = queryset.filter(place__area__iexact=area)
        if sigungu:
            queryset = queryset.filter(place__sigungu__iexact=sigungu)
        if ongoing is not None and parse_boolean(ongoing, "ongoing"):
            today = timezone.localdate()
            queryset = queryset.filter(start_date__lte=today, end_date__gte=today)
        if map_only is not None:
            queryset = queryset.filter(
                is_map_available=parse_boolean(map_only, "map_only")
            )

        ordering = {
            "ending": ("end_date", "start_date", "seq"),
            "upcoming": ("start_date", "end_date", "seq"),
            "latest": ("-start_date", "-end_date", "seq"),
        }.get(sort, ("end_date", "start_date", "seq"))
        return queryset.order_by(*ordering)


class CultureDetailAPIView(RetrieveAPIView):
    serializer_class = CultureDetailSerializer
    permission_classes = (AllowAny,)
    lookup_field = "seq"
    lookup_url_kwarg = "seq"
    queryset = CultureEvent.objects.select_related("content_item", "place")
