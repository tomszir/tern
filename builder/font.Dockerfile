FROM node:lts-trixie-slim
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install --no-install-recommends -y ttfautohint python3-fonttools && rm -rf /var/lib/apt/lists/*
