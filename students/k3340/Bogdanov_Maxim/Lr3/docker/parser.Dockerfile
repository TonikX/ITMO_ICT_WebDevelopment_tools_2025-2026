FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /workspace/students/k3340/Bogdanov_Maxim

COPY students/k3340/Bogdanov_Maxim/Lr1/requirements.txt /tmp/lr1-requirements.txt
COPY students/k3340/Bogdanov_Maxim/Lr2/requirements.txt /tmp/lr2-requirements.txt
RUN pip install --no-cache-dir -r /tmp/lr1-requirements.txt -r /tmp/lr2-requirements.txt

COPY students/k3340/Bogdanov_Maxim/Lr1 /workspace/students/k3340/Bogdanov_Maxim/Lr1
COPY students/k3340/Bogdanov_Maxim/Lr2 /workspace/students/k3340/Bogdanov_Maxim/Lr2
COPY students/k3340/Bogdanov_Maxim/Lr3 /workspace/students/k3340/Bogdanov_Maxim/Lr3

WORKDIR /workspace/students/k3340/Bogdanov_Maxim/Lr3
CMD ["uvicorn", "parser_service.app:app", "--host", "0.0.0.0", "--port", "8001"]
