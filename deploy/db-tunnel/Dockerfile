FROM alpine:3.20

RUN apk add --no-cache socat

COPY db-tunnel.sh /usr/local/bin/db-tunnel.sh
RUN chmod +x /usr/local/bin/db-tunnel.sh

ENTRYPOINT ["/bin/sh", "/usr/local/bin/db-tunnel.sh"]
