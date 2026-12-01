FROM oven/bun:1.2.0

WORKDIR /app

COPY --chown=bun:bun package.json ./
COPY --chown=bun:bun server.ts ./

RUN mkdir -p /data && chown bun:bun /data

ENV PORT=10000
ENV DB_PATH=/data/challenge.sqlite

USER bun

EXPOSE 10000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD bun -e 'fetch("http://127.0.0.1:10000/health").then(r => process.exit(r.ok ? 0 : 1)).catch(() => process.exit(1))'

CMD ["bun", "run", "start"]
