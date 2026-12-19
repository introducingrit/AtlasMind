
from services.image_service import get_destination_image


destinations = [
    "Kyoto, Japan",
    "Santorini, Greece",
    "Kolkata, India"
]

print("\n===== ATLASMIND IMAGE INTELLIGENCE =====\n")

for destination in destinations:

    print("Destination:", destination)

    image = get_destination_image(destination)

    if image:

        print("Source:", image["source"])
        print("Image URL:", image["url"])
        print("Photographer:", image["photographer"])

    else:

        print("No image available. Using fallback.")

    print("-" * 50)

print("\nImage service test completed!")
