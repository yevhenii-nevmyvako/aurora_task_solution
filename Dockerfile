FROM python:3.12-slim

WORKDIR /aurora_task_solution

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY setup.py .
COPY src/ src/
COPY scripts/ scripts/
COPY contrib/ contrib/

RUN pip install --no-cache-dir -e .

COPY data/ data/

RUN mkdir -p output

ENTRYPOINT ["aurora"]
