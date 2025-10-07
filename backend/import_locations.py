# Insertion dans la table locations

import json
from msp_backend.models import Location
from django.utils import timezone

batch = []

# Read the entirety of the JSON file

with open("locations_cleaned.json") as f:
    data_list = json.load(f)
    for data in data_list:
        batch.append(Location(
            continent=data.get("continent"),
            country=data.get("country"),
            province_state=data.get("province_state") or None,
            admin2_USA=data.get("admin2_usa") or None,
            iso_code=data.get("iso_code") or None,
            latitude=data.get("latitude"),
            longitude=data.get("longitude"),
            population=int(float(data.get("population"))) if data.get("population") else None,
            who_region=data.get("who_region") or None,
            created_at=timezone.now(),
            updated_at=timezone.now(),
        ))

Location.objects.bulk_create(batch, batch_size=1000)