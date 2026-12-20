from django.db.models import Q
from django.shortcuts import render
from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import engine
from .models import Medicine
from .serializers import ChatSerializer, MedicineSerializer


def index(request):
    return render(request, "chatbot/index.html", {"medicines": Medicine.objects.all()})


@api_view(["POST"])
def chat(request):
    data = ChatSerializer(data=request.data)
    data.is_valid(raise_exception=True)
    result = engine.answer(data.validated_data["message"], data.validated_data.get("context"))
    return Response({
        "reply": result.reply,
        "intent": result.intent,
        "medicine": result.medicine.slug if result.medicine else None,
        "suggestions": result.suggestions,
        "alert": result.alert,
    })


class MedicineList(generics.ListAPIView):
    serializer_class = MedicineSerializer

    def get_queryset(self):
        q = self.request.query_params.get("q", "").strip()
        queryset = Medicine.objects.all()
        if q:
            queryset = queryset.filter(Q(name__icontains=q) | Q(aliases__icontains=q) | Q(uses__icontains=q))
        return queryset


class MedicineDetail(generics.RetrieveAPIView):
    queryset = Medicine.objects.all()
    serializer_class = MedicineSerializer
    lookup_field = "slug"
