from app.services.docker_terminal_service import DockerTerminalService


class BrowserTool:
    """
    Runs Playwright scripts inside the sandbox container
    to browse, interact with, and test pages.
    """

    def __init__(self, terminal_service):
        self.terminal_service = terminal_service

    # ------------------------------------------------------------
    # Public actions
    # ------------------------------------------------------------

    def browse(
        self,
        context,
        url: str,
        action: str = "screenshot",
        selector: str | None = None,
    ):
        if action == "screenshot":
            import time
            output_path = f"screenshots/screenshot_{int(time.time())}.png"
            script = self._screenshot_script(url, output_path=output_path)
        elif action == "get_text":
            script = self._get_text_script(url, selector or "body")
        else:
            raise ValueError(f"Unsupported browser action: {action}")

        return self._run_script(context, script)


    def click(self, context, url: str, selector: str):
        script = (
            "from playwright.sync_api import sync_playwright\n"
            "with sync_playwright() as p:\n"
            "    browser = p.chromium.launch()\n"
            "    page = browser.new_page()\n"
            f'    page.goto("{url}", wait_until="networkidle")\n'
            f'    page.click("{selector}")\n'
            '    page.wait_for_load_state("networkidle")\n'
            '    page.screenshot(path="screenshot.png")\n'
            '    print("OK: clicked and captured result")\n'
            "    browser.close()\n"
        )
        return self._run_script(context, script)

    def fill_form(
        self,
        context,
        url: str,
        fields: dict[str, str],
        submit_selector: str | None = None,
    ):
        fill_lines = "\n".join(
            f'    page.fill("{selector}", "{value}")'
            for selector, value in fields.items()
        )

        submit_line = ""
        if submit_selector:
            submit_line = (
                f'    page.click("{submit_selector}")\n'
                '    page.wait_for_load_state("networkidle")\n'
            )

        script = (
            "from playwright.sync_api import sync_playwright\n"
            "with sync_playwright() as p:\n"
            "    browser = p.chromium.launch()\n"
            "    page = browser.new_page()\n"
            f'    page.goto("{url}", wait_until="networkidle")\n'
            f"{fill_lines}\n"
            f"{submit_line}"
            '    page.screenshot(path="screenshot.png")\n'
            '    print("OK: form filled")\n'
            "    browser.close()\n"
        )
        return self._run_script(context, script)

    def check_status(
        self,
        context,
        url: str,
        max_attempts: int = 5,
        delay: int = 1,
    ):
        script = (
            "import urllib.request, time, sys\n"
            f'url = "{url}"\n'
            f"for attempt in range({max_attempts}):\n"
            "    try:\n"
            "        urllib.request.urlopen(url, timeout=2)\n"
            '        print("OK: server responding")\n'
            "        sys.exit(0)\n"
            "    except Exception:\n"
            f"        time.sleep({delay})\n"
            'print("FAIL: server did not respond in time")\n'
            "sys.exit(1)\n"
        )

        # Worst case: every attempt times out (2s) then sleeps (delay),
        # plus a buffer for script startup/teardown overhead.
        run_timeout = (max_attempts * (2 + delay)) + 15

        return self._run_script(
            context,
            script,
            script_path="_status_check.py",
            timeout=run_timeout,
        )

    # ------------------------------------------------------------
    # Script builders
    # ------------------------------------------------------------

    def _screenshot_script(self, url: str, output_path: str) -> str:
        return (
            "import os\n"
            "from playwright.sync_api import sync_playwright\n"
            f'os.makedirs(os.path.dirname("{output_path}") or ".", exist_ok=True)\n'
            "with sync_playwright() as p:\n"
            "    browser = p.chromium.launch()\n"
            "    page = browser.new_page()\n"
            f'    page.goto("{url}", wait_until="networkidle")\n'
            f'    page.screenshot(path="{output_path}")\n'
            f'    print("OK: screenshot saved to {output_path}")\n'
            "    browser.close()\n"
        )

    def _get_text_script(self, url: str, selector: str) -> str:
        return (
            "from playwright.sync_api import sync_playwright\n"
            "with sync_playwright() as p:\n"
            "    browser = p.chromium.launch()\n"
            "    page = browser.new_page()\n"
            f'    page.goto("{url}", wait_until="networkidle")\n'
            f'    text = page.inner_text("{selector}")\n'
            "    print(text)\n"
            "    browser.close()\n"
        )

    # ------------------------------------------------------------
    # Shared execution helper
    # ------------------------------------------------------------

    def _run_script(
        self,
        context,
        script: str,
        script_path: str = "_browser_task.py",
        timeout: int | None = None,
    ):
        write_result = self.terminal_service.execute_command(
            context=context,
            command=f"cat > {script_path} << 'EOF'\n{script}\nEOF",
            cwd=".",
        )

        if not write_result.success:
            return write_result

        run_result = self.terminal_service.execute_command(
            context=context,
            command=f"python {script_path}",
            cwd=".",
            timeout=timeout,
        )

        self.terminal_service.execute_command(
            context=context,
            command=f"rm -f {script_path}",
            cwd=".",
        )

        return run_result
