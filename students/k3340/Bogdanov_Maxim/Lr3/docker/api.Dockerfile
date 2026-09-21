FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /workspace/students/k3340/Bogdanov_Maxim/Lr1

COPY students/k3340/Bogdanov_Maxim/Lr1/requirements.txt /tmp/lr1-requirements.txt
RUN pip install --no-cache-dir -r /tmp/lr1-requirements.txt

COPY students/k3340/Bogdanov_Maxim/Lr1 /workspace/students/k3340/Bogdanov_Maxim/Lr1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
