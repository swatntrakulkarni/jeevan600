def validate_coordinates(latitude, longitude):
    lat, lon = float(latitude), float(longitude)
    if not (-90 <= lat <= 90 and -180 <= lon <= 180): raise ValueError("Invalid coordinates")
    return lat, lon
