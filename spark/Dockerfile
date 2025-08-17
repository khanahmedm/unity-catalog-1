FROM bitnami/spark:3.3.2

USER root
RUN install_packages wget openjdk-17-jdk python3-pip nano

# Install Delta Lake and PySpark requirements
RUN pip install pyspark==3.3.2 delta-spark==2.2.0

# No entrypoint, so you can log in manually
CMD [ "bash" ]

