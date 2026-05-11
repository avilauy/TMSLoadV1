FROM eclipse-temurin:17-jdk-jammy

ARG JMETER_VERSION=5.6.3

RUN apt-get update && apt-get install -y \
    wget \
    unzip \
    python3 \
    python3-pip \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN wget https://archive.apache.org/dist/jmeter/binaries/apache-jmeter-${JMETER_VERSION}.zip \
    && unzip apache-jmeter-${JMETER_VERSION}.zip -d /opt \
    && rm apache-jmeter-${JMETER_VERSION}.zip

ENV JMETER_HOME=/opt/apache-jmeter-${JMETER_VERSION}
ENV PATH=$JMETER_HOME/bin:$PATH

WORKDIR /app

COPY test-plans /app/test-plans
COPY data /app/data
COPY scripts /app/scripts

RUN mkdir -p /app/results /app/reports/html \
    && chmod +x /app/scripts/*.sh || true

CMD ["bash"]