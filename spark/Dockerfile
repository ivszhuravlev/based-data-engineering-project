FROM apache/spark:3.4.1

WORKDIR /opt/spark/work-dir

# PROJECT FILES
COPY ./src /opt/spark/work-dir/src
COPY ./src/spark_pgsql/spark_streaming.py /opt/spark/work-dir/spark_streaming.py

ENV POSTGRES_DOCKER_USER=host.docker.internal
ENV POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
