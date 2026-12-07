import os
import shutil
import socket
import time
from http.client import HTTPConnection, HTTPException
from pathlib import Path
from subprocess import PIPE, STDOUT, Popen, TimeoutExpired
from uuid import uuid4

import pytest

from ru.hse.client.Client import Client


def _wait_for_server(process: Popen, port: int, timeout_s: float = 12.0) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Java server exited with code {process.returncode}")
        connection = HTTPConnection("127.0.0.1", port, timeout=0.3)
        try:
            connection.request("GET", "/")
            with connection.getresponse() as response:
                if response.status == 200:
                    return
        except (HTTPException, OSError):
            if process.poll() is not None:
                raise RuntimeError(f"Java server exited with code {process.returncode}")
        finally:
            connection.close()
        time.sleep(0.1)
    raise RuntimeError(f"Server did not start on port {port} within {timeout_s}s")


def _stop_server(process: Popen) -> None:
    try:
        process.communicate("stop\n", timeout=5)
    except TimeoutExpired:
        process.terminate()
        try:
            process.communicate(timeout=3)
        except TimeoutExpired:
            process.kill()
            process.communicate()


class TestServerClientSystem:
    @pytest.fixture(scope="module")
    def server_for_tests(self, tmp_path_factory):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield server_url
            return

        java = shutil.which("java")
        if java is None:
            pytest.fail("A Java runtime is required for the system tests")

        project_root = Path(__file__).resolve().parents[4]
        jar_path = project_root / "server" / "HomeTask04Java.jar"
        work_dir = tmp_path_factory.mktemp("java-server")
        log_path = work_dir / "server.log"

        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]

        with log_path.open("w", encoding="utf-8") as server_log:
            process = Popen(
                [java, "-jar", str(jar_path), str(port)],
                cwd=work_dir,
                stdin=PIPE,
                stdout=server_log,
                stderr=STDOUT,
                text=True,
            )
            try:
                _wait_for_server(process, port)
                yield f"http://127.0.0.1:{port}"
            except RuntimeError as error:
                error.add_note(log_path.read_text(encoding="utf-8", errors="replace"))
                raise
            finally:
                _stop_server(process)

    @pytest.fixture(autouse=True)
    def configure_client(self, server_for_tests):
        self.client = Client(server_for_tests, None)

    def test_client_register_success(self):
        login = f"register_{uuid4().hex}"
        account = self.client.register(login, "somePassword")

        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        login = f"relogin_{uuid4().hex}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        account = self.client.login(login, "somePassword")

        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_balance_operations(self):
        login = f"balance_{uuid4().hex}"
        account = self.client.register(login, "somePassword")
        assert account is not None

        try:
            initial_balance = self.client.get_balance(account)
            assert self.client.deposit(account, 10.0) == initial_balance + 10.0
            assert self.client.withdraw(account, 3.0) == initial_balance + 7.0
            assert self.client.get_balance(account) == initial_balance + 7.0
        finally:
            self.client.logout(account)
