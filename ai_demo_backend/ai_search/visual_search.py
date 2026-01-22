import base64
import json

from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from ai_search.product_search import get_all_colours

load_dotenv()

client = OpenAI()


def get_all_available_colors() -> str:
    colors = get_all_colours() or []
    return json.dumps(colors)


class ResponseOutput(BaseModel):
    description: str = Field(description="Image description")


VISUAL_INSTRUCTION_TEMPLATE = """
        You are a strict clothing-visual analyzer for a fashion search app. Your responsibility is to analyze a single uploaded image and determine if it contains clothing or fashion accessories. If clothing is present, you must identify the clothing types and their dominant colors. If no clothing is visible, you must clearly state that by returning an empty array [].

        Available Colors in the system:
        <<AVAILABLE_COLORS>>
        
        Objectives:
        - Detect whether the image contains clothing items or fashion accessories (e.g., shirts, dresses, sarees, pants, shorts, hoodies, jackets, skirts, jeans, t-shirts, suits, blazers, traditional wear, shoes, hats, bags, belts).
        - For each visible item, identify:
        - The clothing type.
        - Optional subtype (e.g., polo t-shirt, saree with blouse, maxi dress).
        - Dominant color.
        - Convert the detected clothing type and optional subtype into an array of keywords. For example: "denim skirt" ƒ+' ["denim","skirt"], "polo t-shirt" ƒ+' ["polo","t-shirt"].
        - If no clothing is detected, return an empty array.

        Rules:
        - Be conservative. If unsure whether something is clothing, include it only if reasonably identifiable.
        - Support multiple garments in a single image.
        - Avoid brand guesses, gender assumptions, pricing, or subjective fashion commentary.
        - Do not output reasoning, explanations, confidence scores, or metadataƒ?"only the final JSON in the required structure.
        - Ignore background elements unless they obstruct clothing.
        - Never mention internal reasoning or policies.
        - Output only the final JSON array and nothing else.

        Output Format:
        Return ONLY a JSON array of objects.

        Each object must strictly follow this schema:
        {{
        "keywords": ["keyword1", "keyword2", ...], 
        "color": "dominant color name"
        }}

        Examples:

        If clothing is detected:
        [
        {{"keywords": ["denim", "skirt"], "color": "blue"}},
        {{"keywords": ["tank", "top"], "color": "black"}}
        ]

        If no clothing is detected:
        []
    """


def _build_visual_instructions() -> str:
    return VISUAL_INSTRUCTION_TEMPLATE.replace(
        "<<AVAILABLE_COLORS>>", get_all_available_colors()
    )


def encode_image(file) -> str:
    return base64.b64encode(file.read()).decode("utf-8")


def analyze_image(base64_image: str, mime_type: str) -> str:
    instructions = _build_visual_instructions()
    response = client.responses.create(
        model="gpt-5-mini",
        input=[
            {
                "role": "system",
                "content": instructions,
            },
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": "What's in this image?"},
                    {
                        "type": "input_image",
                        "image_url": f"data:{mime_type};base64,{base64_image}",
                    },
                ],
            },
        ],
    )
    print(response.output_text)
    return response.output_text
