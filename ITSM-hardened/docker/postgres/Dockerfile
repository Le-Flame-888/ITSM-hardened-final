FROM postgres:15-alpine
RUN apk add --no-cache openssl
COPY tls-entrypoint.sh /usr/local/bin/tls-entrypoint.sh
COPY init-app.sh /docker-entrypoint-initdb.d/10-app.sh
RUN chmod 755 /usr/local/bin/tls-entrypoint.sh /docker-entrypoint-initdb.d/10-app.sh
ENTRYPOINT ["tls-entrypoint.sh"]
CMD ["postgres", "-c", "ssl=on", "-c", "ssl_cert_file=/tls/server.crt", "-c", "ssl_key_file=/tls/server.key"]
