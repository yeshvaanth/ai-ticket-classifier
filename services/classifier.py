from google import genai
from dotenv import load_dotenv

from models import TicketResponse
from utils import logger
from confiq.redis_config import redis_client


from services.security import detect_prompt_injection

import os
import json

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def classify_ticket(message: str):

    logger.info(f"Received ticket: {message}")

    cached_response = redis_client.get(message)

    if cached_response:

        logger.info("Returning response from Redis cache")

        return TicketResponse(**json.loads(cached_response))

    if detect_prompt_injection(message):

        logger.warning("Prompt injection attempt detected")

        return TicketResponse(
            category="Blocked",
            priority="Low",
            sentiment="Neutral",
            team="Security Team"
        )

    try:

        prompt = f"""
        Classify this support ticket.

        Return ONLY valid JSON.

        Required fields:
        - category
        - priority
        - sentiment
        - team

        Ticket:
        {message}
        """

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        text = response.text

        logger.info("Gemini response generated successfully")

        cleaned = (
            text.replace("```json", "")
            .replace("```", "")
            .strip()
        )

        data = json.loads(cleaned)

        validated_response = TicketResponse(**data)
        redis_client.set(
            message,
            validated_response.model_dump_json(),
            ex=3600
        )

        return validated_response

    except Exception as e:

        logger.error(f"AI ERROR: {e}")

        return TicketResponse(
            category="Unknown",
            priority="Low",
            sentiment="Neutral",
            team="Support Team"
        )