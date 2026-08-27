def classify_complaint(text):
    text = text.lower()
    keywords = {
        "IT / Network": ["wifi", "internet", "computer", "network", "portal"],
        "Cleanliness": ["clean", "garbage", "waste", "dirty"],
        "Infrastructure": ["light", "fan", "projector", "bench", "building"],
        "Canteen": ["food", "canteen", "mess"],
        "Hostel": ["hostel", "room", "water"]
    }
    for category, words in keywords.items():
        if any(word in text for word in words):
            return category
    return "Other"
