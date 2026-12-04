FROM httpd:2.4-alpine
# Apply available security fixes even when the upstream image predates them.
RUN apk upgrade --no-cache
COPY index.html /usr/local/apache2/htdocs/index.html
