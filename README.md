AI Ticket Classifier

An AI-powered support ticket classification system built using FastAPI and Gemini API.

Features
-----------------------------------
Classifies support tickets using AI
Structured JSON responses with Pydantic validation
Prompt injection protection
Redis caching for faster responses
Logging and error handling
Swagger API documentation

Tech Stack
------------------------------------------------
Python
FastAPI
Gemini API
Redis
Pydantic

Run Server
----------------------------------------------
uvicorn main:app --reload

Open Swagger Docs:
---------------------------------------
http://127.0.0.1:8000/docs
