# Use a lightweight Python image
FROM python:3.11-slim

# Create app directory
WORKDIR /app

# Install dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy app sources
COPY AroghiyaUllagam/ ./

# Expose Flask port
EXPOSE 8080

# Use the PORT env variable set by Cloud Run
ENV PORT 8080

# Start the app
CMD ["python", "app.py"]
