FROM benchmark-base:latest

RUN apt-get update && apt-get install -y --no-install-recommends \
      postgresql \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --break-system-packages --no-cache-dir \
      "fastapi[standard]>=0.141.1,<1.0.0" python-multipart~=0.0.27 \
      "email-validator>=2.1.0.post1,<3.0" tenacity~=8.2 "pydantic>2.0" \
      emails~=1.1 jinja2~=3.1 alembic~=1.12 "httpx>=0.25.1,<1.0" \
      "psycopg[binary]>=3.3.4,<4.0" "sqlmodel>=0.0.39,<1.0" \
      pydantic-settings~=2.2 pyjwt~=2.13 "pwdlib[argon2,bcrypt]>=0.3.0" \
      pytest~=8.4

COPY project/ /project/
