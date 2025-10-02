from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
import pandas as pd
import numpy as np
import io

class UploadCSV(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        csv_file = request.FILES['file']
        df = pd.read_csv(csv_file)

        # --- HPI/HEI CALCULATION ---
        limits = {"Fe":0.3, "Mn":0.1, "As":0.01, "Pb":0.01, "Cd":0.003}
        metals = list(limits.keys())

        def compute_hpi_row(row):
            sub_indices = []
            for m in metals:
                if m in row:
                    C = row[m]; L = limits[m]
                    sub = (C / L) * 100 if L > 0 else 0
                    sub_indices.append(sub)
            return np.mean(sub_indices)

        def classify_hpi(v):
            if v < 100: return "Safe"
            elif v <= 150: return "Moderate"
            else: return "Unsafe"

        df["HPI"] = df.apply(compute_hpi_row, axis=1)
        df["Category"] = df["HPI"].apply(classify_hpi)

        # ✅ Return JSON (for maps + charts)
        return Response(df.to_dict(orient="records"))
