FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application
COPY app.py .

# Set environment variables (you should set these in Hugging Face Spaces secrets)
# ENV TELEGRAM_TOKEN=your_token_here
# ENV GROQ_API_KEY=your_api_key_here

# Run the bot
CMD ["python", "app.py"]
