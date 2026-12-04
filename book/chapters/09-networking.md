# 9. Networking: connect services deliberately

## Learning outcomes

You will distinguish a host port from a container port, communicate through a user-defined network, use DNS names instead of container IP addresses, and explain why the QR generator needs no listening port.

## Every connection has a point of view

Imagine a browser, a web container, and a database container. Each has a different meaning for `localhost`: it means the network namespace of the process making the request. From your browser, `localhost` is your computer. From inside a typical container, it is that container. A database in another container is therefore not normally available at `localhost` to the web container.

Containers attached to a user-defined bridge network can contact each other by container name or network alias. Docker supplies DNS resolution on that network. Compose creates a project network and gives its services DNS names such as `gallery`. Container addresses can change after replacement; names express the relationship you actually want.

There are several network drivers. Bridge is the usual choice for containers on one Docker Engine. Host networking shares the host's network namespace where supported and changes isolation and port behavior. None disables ordinary network connectivity. Overlay networking connects participating Docker hosts in an orchestration setup. Start with bridge; these drivers solve different problems and are not interchangeable performance switches.

## Publish a port for a host client

This standalone lab uses the official Apache HTTP Server image. Its `2.4-alpine` tag is a mutable teaching tag; a release should record a tested version and digest.

```sh
docker run -d --name is218-network-web -p 127.0.0.1:8081:80 httpd:2.4-alpine
docker port is218-network-web
```

Visit `http://localhost:8081` in your browser. Apache listens on container port 80. Docker maps host loopback port 8081 to it. The order is `HOST_IP:HOST_PORT:CONTAINER_PORT`, so reversing 8081 and 80 changes the meaning. Another process already using host port 8081 causes a conflict even when it belongs to a different application.

The explicit `127.0.0.1` keeps this classroom endpoint bound to the host's IPv4 loopback interface. Omitting it commonly publishes on all host interfaces, which can make the service reachable from other machines depending on routing and firewall rules.

`EXPOSE 80` in a Dockerfile describes an intended listening port. It does not itself create a host port mapping or make the application listen. Likewise, publishing a port cannot repair an application that never starts a server. Applications intended to accept traffic from outside their container usually need to listen on a suitable container interface, such as `0.0.0.0`, rather than only container loopback.

## Connect containers without publishing more ports

Attach Apache to a dedicated network and make a request from a short-lived client:

```sh
docker network create is218-network-lab
docker network connect is218-network-lab is218-network-web
docker run --rm --network is218-network-lab alpine:3.22 wget -qO- http://is218-network-web:80
docker network inspect is218-network-lab
```

The helper prints the Apache default page, typically containing “It works!”. Inside the network, it uses the server's container port 80, not host port 8081. The helper requires no published port because it initiates the connection. This distinction is central to designing applications: only publish endpoints that host clients need to reach.

Now try a request that should fail:

```sh
docker run --rm --network is218-network-lab alpine:3.22 wget -T 3 -qO- http://localhost:80
```

The client container has no web server at its own loopback port 80. The failure is evidence about the address you chose, not proof that Apache is broken. Return to the service name and the request should succeed.

Both attached containers have networking beyond the lab bridge according to their network configuration. Membership in a bridge network is not an authorization system. An application still needs appropriate authentication and data access rules.

## Apply the model to the course project

The Python QR generator encodes a URL as image data. It does not fetch that URL, and it does not serve HTTP. It can generate a QR code for an HTTPS address even with ordinary networking disabled:

```sh
docker run --rm --network none is218-qr:1.0 --url https://www.njit.edu --output /data/offline.png
```

This example intentionally has no persistent mount, so the generated image disappears with the container. Add the volume from Chapter 8 when you want to keep it. `--network none` does not disable filesystem mounts or change the URL text inside the QR image.

The Compose project separates the batch job (`qr`) from the HTTP service (`gallery`). They share image files through a volume. The gallery serves those files on container port 80 and publishes host port 8080. Filesystem sharing is not a network request, and the QR service does not need a port merely because another service displays its output.

In an application with a database, the web service would normally contact a service name such as `db` on the database's internal port. A host database port is optional and useful only when a host tool needs direct access. Connecting to a hostname proves reachability; it does not prove that a database has completed startup. Use readiness checks and application retries for that separate concern.

## Diagnose in layers

Ask, in order: Is the destination process running? Is it listening on the intended interface and port? Are both containers on a common network? Does the service name resolve? Is the client using the internal port or the host port appropriate to its location? Finally, do application credentials and protocol settings match?

Useful evidence includes:

```sh
docker ps
docker logs is218-network-web
docker inspect is218-network-web
docker network inspect is218-network-lab
```

Do not assume every image contains `curl`, `ping`, or a shell. A disposable helper on the same network can provide diagnostic tools without changing the application image.

## Practice and review

Prove that the browser request and helper request reach the same server through different addresses. Record both complete URLs and identify which port belongs to the host. Disconnect the server from the lab network, predict the helper's result, and then reconnect it.

```sh
docker network disconnect is218-network-lab is218-network-web
docker network connect is218-network-lab is218-network-web
```

Clean up the standalone lab:

```sh
docker stop is218-network-web
docker rm is218-network-web
docker network rm is218-network-lab
```

1. Why does a client use port 80 internally but port 8081 from the host?
2. Why is a service name more durable than an inspected container IP?
3. What does `EXPOSE` change, and what additional steps does an HTTP server require?
4. Why can the QR generator run with `--network none`?

Further reading: [networking overview](https://docs.docker.com/engine/network/), [bridge networks](https://docs.docker.com/engine/network/drivers/bridge/), [port publishing](https://docs.docker.com/engine/network/port-publishing/), and the [official Apache HTTP Server image](https://hub.docker.com/_/httpd).

[Contents](../index.md)
