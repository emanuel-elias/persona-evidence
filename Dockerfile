FROM python:3.12-slim
WORKDIR /app

COPY pyproject.toml README.md ./
COPY src src
RUN pip install --no-cache-dir .

# The catalog. excerpts.json is optional, and the pattern avoids an error when it does not exist.
COPY guide.yaml uses.yaml challenges.yaml excerpts.jso[n] ./
COPY studies studies
COPY insights insights
COPY evals evals

# The server does not run as root.
RUN useradd --create-home app && mkdir -p site results inbox && chown -R app /app
USER app

EXPOSE 8020
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s \
  CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8020/')"]
ENTRYPOINT ["pev"]
CMD ["serve", "--host", "0.0.0.0"]
