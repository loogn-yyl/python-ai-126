import signal, sys, time

def bye(*_):
    print("got SIGTERM, exit gracefully", flush=True)
    sys.exit(0)

signal.signal(signal.SIGTERM, bye)
print("running", flush=True)
while True:
    time.sleep(1)
