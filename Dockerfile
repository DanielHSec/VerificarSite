FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /srv
COPY requirements.lock .
RUN python -m pip install --no-cache-dir --require-hashes -r requirements.lock \
    && useradd --system --no-create-home --uid 10001 verifier
COPY verificarsite/ verificarsite/
USER 10001
EXPOSE 5000
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD ["python","-c","import http.client as h; c=h.HTTPConnection('127.0.0.1',5000,timeout=2); c.request('GET','/health'); assert c.getresponse().status==200"]
CMD ["waitress-serve","--listen=0.0.0.0:5000","--threads=6","--max-request-body-size=16384","verificarsite.web:app"]
