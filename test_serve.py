"""Start the Cloud Run entry point the way the container does."""
import os
import socket
import subprocess
import sys
import unittest
from pathlib import Path

from mcp_scenario import HOST, verify

ROOT = Path(__file__).parent


def start(host, port):
    env = dict(os.environ, ATLAS_SERVICE_HOST=host, PORT=str(port))
    return subprocess.Popen([sys.executable, "serve.py"], cwd=ROOT, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class ServeTests(unittest.TestCase):
    def test_live_entry_point(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        process = start(HOST, port)
        try:
            verify(port)
        finally:
            process.terminate()
            process.wait(timeout=15)

    def test_rejects_a_bad_service_host(self):
        for host in ("https://" + HOST, HOST + "/mcp", "example.com"):
            process = start(host, 0)
            try:
                self.assertNotEqual(process.wait(timeout=30), 0, host)
            finally:
                process.kill()
                process.wait()


if __name__ == "__main__":
    unittest.main()
