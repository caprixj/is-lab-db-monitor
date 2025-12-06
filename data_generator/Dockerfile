FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run the script unbuffered so logs show up immediately
CMD ["python", "-u", "main.py"]