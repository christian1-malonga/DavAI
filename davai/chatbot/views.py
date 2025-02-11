from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import  MedicineSerializer

class MedicineQueryView(APIView):
    def get(self, request, medicine_name):
        # Sample mock data for medicine queries
        medicines = {
            'paracetamol': {
                'name': 'Paracetamol',
                'description': 'Used to treat fever and mild pain.',
                'dosage': '500mg every 4-6 hours',
                'side_effects': 'Nausea, dizziness, rash.'
            },
            'ibuprofen': {
                'name': 'Ibuprofen',
                'description': 'Used to reduce fever and inflammation.',
                'dosage': '200-400mg every 4-6 hours',
                'side_effects': 'Stomach upset, dizziness.'
            },
        }

        # Fetch medicine details
        medicine = medicines.get(medicine_name.lower())

        if medicine:
            return Response(medicine)
        else:
            return Response({'error': 'Medicine not found'}, status=status.HTTP_404_NOT_FOUND)


def index(request):
    return render(request, 'chatbot/index.html')

