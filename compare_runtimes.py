"""Simple runner to compare wall-clock runtimes of Selenium and Playwright tests.

It executes the two test scripts as separate Python processes and reports elapsed time and exit code.
"""
import subprocess
import time
import sys
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent


def run_and_time(cmd):
    start = time.time()
    print(f"Running: {cmd}")
    # Capture stdout/stderr to save into artifacts
    proc = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    elapsed = time.time() - start

    return {
        'returncode': proc.returncode,
        'elapsed': elapsed,
        'stdout': proc.stdout,
        'stderr': proc.stderr,
    }


def main():
    # Run Selenium
    artifacts = ROOT / 'Artifacts'
    artifacts.mkdir(exist_ok=True)

    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')

    selenium_cmd = f"python \"{ROOT / 'selenium_test.py'}\""
    result_s = run_and_time(selenium_cmd)
    # save logs
    sel_out = artifacts / f"selenium_stdout_{ts}.log"
    sel_err = artifacts / f"selenium_stderr_{ts}.log"
    sel_meta = artifacts / f"selenium_meta_{ts}.txt"
    sel_out.write_text(result_s['stdout'], encoding='utf-8')
    sel_err.write_text(result_s['stderr'], encoding='utf-8')
    sel_meta.write_text(f"exit={result_s['returncode']}\nelapsed={result_s['elapsed']:.2f}\n", encoding='utf-8')
    print(f"Selenium: exit={result_s['returncode']} time={result_s['elapsed']:.2f}s logs: {sel_out}, {sel_err}")

    # Run Playwright
    playwright_cmd = f"python \"{ROOT / 'playwright_test.py'}\""
    result_p = run_and_time(playwright_cmd)
    # save logs
    pw_out = artifacts / f"playwright_stdout_{ts}.log"
    pw_err = artifacts / f"playwright_stderr_{ts}.log"
    pw_meta = artifacts / f"playwright_meta_{ts}.txt"
    pw_out.write_text(result_p['stdout'], encoding='utf-8')
    pw_err.write_text(result_p['stderr'], encoding='utf-8')
    pw_meta.write_text(f"exit={result_p['returncode']}\nelapsed={result_p['elapsed']:.2f}\n", encoding='utf-8')
    print(f"Playwright: exit={result_p['returncode']} time={result_p['elapsed']:.2f}s logs: {pw_out}, {pw_err}")

    print("\nSummary:")
    print(f"Selenium -> {result_s['elapsed']:.2f}s (exit {result_s['returncode']})")
    print(f"Playwright -> {result_p['elapsed']:.2f}s (exit {result_p['returncode']})")

    if result_s['returncode'] != 0 or result_p['returncode'] != 0:
        sys.exit(1)


if __name__ == '__main__':
    main()
