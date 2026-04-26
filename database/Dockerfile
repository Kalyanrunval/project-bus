FROM mysql:8.0

# Set environment variables
ENV MYSQL_ROOT_PASSWORD=rootpassword
ENV MYSQL_DATABASE=bus_booking_system
ENV MYSQL_USER=bus_user
ENV MYSQL_PASSWORD=bus_password

# Copy initialization script only
COPY init.sql /docker-entrypoint-initdb.d/

# Expose MySQL port
EXPOSE 3306
