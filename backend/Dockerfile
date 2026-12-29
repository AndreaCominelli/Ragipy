FROM ghcr.io/astral-sh/uv:python3.14-dhi

# workdir create directory if not exists and set it to the current working directory
WORKDIR /app/data/papers 
WORKDIR /app/data/json
# to set up the current working directory as app
WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN ["uv", "sync", "--locked", "--no-dev", "--no-install-project", "--no-cache"]

COPY . ./

ENV UV_PIP_SYSTEM_PYTHON=1

RUN ["uv", "sync", "--locked", "--no-dev", "--no-cache"]

EXPOSE 8000

CMD ["uv", "run", "fastapi", "dev", "--host", "0.0.0.0"]