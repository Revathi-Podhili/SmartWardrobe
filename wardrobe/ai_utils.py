
import json
import base64
from groq import Groq
from django.conf import settings


client = Groq(
    api_key=settings.GROQ_API_KEY
)


# 1. Detect clothing category and color from uploaded image
def detect_clothing(image_file):

    image_bytes = image_file.read()
    image_file.seek(0)

    image_base64 = base64.b64encode(
        image_bytes
    ).decode("utf-8")

    mime_type = image_file.content_type or "image/jpeg"

    image_url = f"data:{mime_type};base64,{image_base64}"

    prompt = """
    Analyze the clothing item in this image.

    Identify:
    1. Clothing category (examples: Shirt, T-Shirt,
       Jeans, Trousers, Dress, Saree, Kurti).
    2. Main color of the clothing item.

    Return only valid JSON in this format:
    {
        "category": "Shirt",
        "color": "White"
    }

    Do not include explanations.
    """

    response = client.chat.completions.create(
        model="qwen/qwen3.8-27b",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_url
                        }
                    }
                ]
            }
        ],
        response_format={"type": "json_object"},
        max_completion_tokens=300
    )

    result = json.loads(
        response.choices[0].message.content
    )

    return result


# 2. Generate AI outfit suggestions

def generate_outfit_suggestions(clothes, occasion):

    # Exclude jeans and denim for interviews
    if occasion == "Interview":
        suitable_clothes = [
            item for item in clothes
            if "jeans" not in item.category.lower()
            and "denim" not in item.category.lower()
        ]
    else:
        suitable_clothes = list(clothes)

    wardrobe_items = [
        {
            "id": item.id,
            "category": item.category,
            "color": item.color
        }
        for item in suitable_clothes
    ]

    if not wardrobe_items:
        return {"outfits": []}

    prompt = f"""
    You are a professional fashion stylist.

    Occasion: {occasion}

    Available clothes:
    {json.dumps(wardrobe_items)}

    Generate up to 3 different outfit combinations.

    RULES:
    1. Use only the provided clothing IDs.
    2. Never invent clothes, colors or IDs.
    3. Each outfit must be different.
    4. Suggest combinations appropriate for the occasion.
    5. Include a title, reason and styling tip.
    6. For Interview, recommend formal and professional outfits.
    7. For Interview, use formal trousers and shirts where available.
    8. NEVER recommend jeans or denim for Interview.
    9. If there are not enough suitable formal clothes,
       return fewer suggestions.
    10. Do not invent formal clothes that are not available.

    Return ONLY valid JSON:

    {{
        "outfits": [
            {{
                "title": "Outfit name",
                "items": [1, 2],
                "reason": "Why this outfit works",
                "styling_tip": "Styling advice"
            }}
        ]
    }}
    """

    response = client.chat.completions.create(
        model="qwen/qwen3.8-27b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_completion_tokens=1500,
        response_format={"type": "json_object"}
    )

    result = json.loads(response.choices[0].message.content)

    # Validate returned IDs against eligible wardrobe items
    allowed_ids = {item.id for item in suitable_clothes}

    valid_outfits = []

    for outfit in result.get("outfits", []):
        item_ids = outfit.get("items", [])

        if (
            isinstance(item_ids, list)
            and len(item_ids) >= 2
            and all(
                isinstance(item_id, int) and item_id in allowed_ids
                for item_id in item_ids
            )
        ):
            valid_outfits.append(outfit)

    result["outfits"] = valid_outfits[:3]

    return result
