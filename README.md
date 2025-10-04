# µPy (upy): Alpine-based MicroPython Docker image

This project provides a Dockerfile for running MicroPython on an Alpine-based
Docker image.  An example script is provided that emulates a mock sensor that
publishes signed messages (using HMAC-SHA256) to a MQTT broker every few seconds.

The following changes are made to the Unix port of Micropython ("standard" variant):

- The `-Werror` compile flag is removed.
- To handle POSIX signals such as SIGTERM, we modify the `manifest.py` file to
  provide the [`signal` module from `micropython-lib/unix-ffi`](https://github.com/micropython/micropython-lib/tree/master/unix-ffi/signal).
- Several modules required by our example script are preinstalled in the `Dockerfile`.

The final Docker image size is about 9.2MB.
