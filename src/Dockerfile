# Use an ARM-based image for Raspberry Pi
FROM arm32v7/python:3.9-slim

# Set environment variable to avoid prompts
ENV DEBIAN_FRONTEND=noninteractive
ENV TZ=Asia/Singapore

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements.txt file and install dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your Flask application files into the container
COPY . .

# Expose the Flask default port (5000)
EXPOSE 5000

# Set the environment variables for Flask
ENV FLASK_APP=app.py
ENV FLASK_RUN_HOST=0.0.0.0

# Run Flask in the container
CMD ["app.py", "run"]
