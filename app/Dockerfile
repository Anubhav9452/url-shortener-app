FROM python:3.12-slim

WORKDIR /app

# Copy only requirements first, so Docker can cache the install layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the code (changes often, so it goes after the install)
COPY app.py .

# TODO A: create a non-root user and switch to it
RUN useradd -m --create-home appuser
USER appuser
# TODO B: document the port the app listens on
EXPOSE 8080
# TODO C: start the app with gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "app:app"]