"""
Vision Service
Lets the AI "see" an image: we send a picture plus a question to a
vision-capable model and get back a text answer.

This is kept separate from ai_service.py because we pin a specific
vision model (VISION_MODEL) for consistent panel analysis, instead of
letting the chat router pick a random model each time.
"""

import os
import base64
import logging

from services.ai_service import get_client

logger=logging.getLogger(__name__)
# Vision-capable models, tried in order. Free vision models are often flaky
# (they can accept a request but return nothing), so we keep a fallback.
# The first is set in .env; the second runs if the first fails.
PRIMARY_VISION_MODEL = os.getenv("VISION_MODEL", "nvidia/nemotron-3.5-super-vl:free")
FALLBACK_VISION_MODELS = [
    "google/gemma-4-31b-it:free",
    "google/gemma-4-26b-a4b-it:free",
]


def get_vision_chain() -> list:
    """Return the ordered list of vision models to try."""
    chain = [PRIMARY_VISION_MODEL]
    for model in FALLBACK_VISION_MODELS:
        if model not in chain:
            chain.append(model)
    return chain

MIME_TYPES={
    ".jpg":"image/jpeg",
    ".png":"image/png",
    ".jpeg":"image/jpeg",
    ".webp":"image/webp",

}

def encode_image(image_path: str) -> str:
    """Turn an image file into a data URL the model can read."""
    extension = os.path.splitext(image_path)[1].lower()
    mime_type = MIME_TYPES.get(extension, "image/jpeg")

    with open(image_path, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode("utf-8")

    return f"data:{mime_type};base64,{encoded}"

async def analyze_image(image_path:str,question:str)->str:
    """
    Ask a vision model one question about one image.

    image_path : path to an image on disk
    question   : what we want to know about it
    Returns    : the model's text answer (or a friendly error message)
    """
    # max_retries=0: stop the SDK from retrying a slow/timed-out model three
    # times. Free models are slow; one attempt keeps the tool from hanging.
    client=get_client().with_options(max_retries=0)
    image_data=encode_image(image_path)
    last_error=None

    for model in get_vision_chain():
        try:
            response=await client.chat.completions.create(
                model=model,
                timeout=30,
                messages=[
                    {
                        "role":"user",
                        "content":[
                            {"type":"text","text":question},
                            {"type":"image_url","image_url":{"url":image_data}},
                        ],
                    }
                ],
            )
        except Exception as error:
            logger.warning("Vision model %s failed, trying next: %s", model, error)
            last_error=error
            continue

        if response.choices:
            answer = response.choices[0].message.content
            if answer and answer.strip():
                return answer

        logger.warning("Vision model %s returned nothing, trying next", model)

    logger.error("All vision models failed: %s", last_error)
    return "I could not read that image. The vision model failed. Please try again."





        