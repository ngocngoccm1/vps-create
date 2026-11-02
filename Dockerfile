FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends python3 ca-certificates tini \
    && rm -rf /var/lib/apt/lists/* && useradd -r -m botuser
WORKDIR /app
COPY bot/ /app/bot/
USER botuser
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["python3", "/app/bot/main.py"]
