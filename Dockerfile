# Use the official lightweight Python image
FROM python:3.10-slim

# Set the working directory in the container
WORKDIR /usr/src/app

# Set the environment variable to run Flask in production mode
ENV FLASK_ENV=production
# Cloud Run will automatically provide and listen on this PORT
ENV PORT=8080 

# Copy requirements file and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your application code to the working directory
# This copies everything in your root folder (app, static, run.py, etc.)
COPY . .

# Cloud Run health checks require the port to be exposed
EXPOSE 8080

# Command to run the application using a robust production server (Gunicorn)
# This is the production-ready replacement for app.run(debug=True)
CMD exec gunicorn --bind :$PORT --workers 2 run:app