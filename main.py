


from fastapi import FastAPI

from models import TicketRequest
from services.classifier import classify_ticket

app = FastAPI()


@app.get("/")
def home():

    return {
        "message": "AI Ticket Classifier Running"
    }


@app.post("/classify")
def classify(ticket: TicketRequest):

    result = classify_ticket(ticket.message)

    return result
