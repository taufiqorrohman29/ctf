FROM python:3.12-slim

RUN useradd -m -u 1000 ctf

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY server.py /app/server.py
COPY flag.txt /app/flag.txt
COPY flag.txt /home/ctf/flag.txt

RUN chown -R ctf:ctf /app /home/ctf \
    && chmod 0444 /home/ctf/flag.txt /app/flag.txt

USER ctf

EXPOSE 835

ENV PORT=835
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

CMD ["python3", "/app/server.py"]
