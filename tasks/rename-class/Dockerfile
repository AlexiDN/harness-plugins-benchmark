FROM benchmark-base:latest

RUN pip install --break-system-packages --no-cache-dir \
      pydantic~=2.13 docker~=7.1 email-validator~=2.3 jinja2~=3.1 pytest~=8.4 \
      "authentik-client==2026.5.6"

COPY project/ /project/
