FROM node:20-alpine

WORKDIR /app

COPY server.js ./server.js
COPY public ./public
COPY challenge.yml ./challenge.yml
COPY README.md ./README.md
COPY AUTHOR_WRITEUP.md ./AUTHOR_WRITEUP.md

RUN mkdir -p /app/runtime

ENV PUBLIC_HOST=0.0.0.0
ENV PUBLIC_PORT=4374

EXPOSE 4374

CMD ["node", "server.js"]
