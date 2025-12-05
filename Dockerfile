FROM docker.gh-proxy.com/docker.io/python:3.13.3 AS base

RUN sed -i 's|deb.debian.org|mirrors.aliyun.com|g' /etc/apt/sources.list.d/debian.sources

ENV UV_VERSION=0.6.14

# 安装编译工具、uv 和浏览器相关依赖
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    make \
    chromium \
    chromium-driver \
    xvfb \
    iputils-ping \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir uv==${UV_VERSION}

FROM base AS packages

WORKDIR /app

# 复制项目依赖文件
COPY pyproject.toml uv.lock ./
RUN uv sync --locked

FROM base AS production

WORKDIR /app

# Copy Python environment and packages
ENV VIRTUAL_ENV=/app/.venv
COPY --from=packages ${VIRTUAL_ENV} ${VIRTUAL_ENV}
ENV PATH="${VIRTUAL_ENV}/bin:${PATH}"

# 复制项目代码
COPY app /app/app

# 启动命令
COPY bin/server.sh /app/server.sh
RUN chmod +x /app/server.sh

ENTRYPOINT ["/bin/bash", "/app/server.sh"]