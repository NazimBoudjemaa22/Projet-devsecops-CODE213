FROM debian:bookworm-slim
LABEL maintainer="audit-sec213"

RUN apt-get update && apt-get install -y --no-install-recommends openssh-server curl iputils-ping


RUN useradd -m -s /bin/bash c213_operator
RUN mkdir -p /run/sshd


CMD ["sh", "-c", "echo \"c213_operator:$PLAYER_PASSWORD\" | chpasswd && exec /usr/sbin/sshd -D -e"]