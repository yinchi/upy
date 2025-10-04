FROM alpine:latest AS builder
ENV MICROPY_STANDALONE=1
WORKDIR /root
RUN apk --no-cache add build-base git python3 autoconf automake libtool libffi-dev pcre2-dev bsd-compat-headers
RUN git clone https://github.com/micropython/micropython.git
WORKDIR /root/micropython/ports/unix
RUN sed -i 's/-Werror//g' Makefile

# Enable additional modules from micropython-lib
# We need `signal` to handle termination signals.
RUN echo 'require("signal")' >> variants/manifest.py

RUN git submodule update --init
RUN make submodules deplibs
RUN make
RUN make install

################################################################################

FROM alpine:latest
COPY --from=builder /usr/local/bin/micropython /usr/local/bin/micropython

# Install dependencies via mip; edit this line if you need more packages.
# Here we emulate a simple sensor that publishes random values to an MQTT broker,
# using HMAC for message signing.
RUN micropython -m mip install hmac umqtt.simple umqtt.robust

WORKDIR /app
ENTRYPOINT [ ]
CMD [ "micropython", "script.py" ]
