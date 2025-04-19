


def get_all_properties():
    query = """
    SELECT p.*, pc.latitude, pc.longitude, ud.*
    FROM properties p
    LEFT JOIN postcode_coordinates pc ON p.postcode = pc.postcode
    LEFT JOIN university_distances ud ON p.uprn = ud.uprn
    """
    # Execute query and return as a DataFrame
    ...
