"""Check exact-date official inputs before publishing R1."""
import os
import subprocess
import sys
import time


def run_with_retries(command, attempts=3):
    for attempt in range(attempts):
        result = subprocess.run(command, check=False)
        if result.returncode != 75:
            return result.returncode
        if attempt + 1 < attempts:
            time.sleep(20)
    return 75


def main():
    target = os.environ["TARGET_DATE"]
    snapshot = [sys.executable, "-m", "r1.market_snapshot", "--date", target,
                "--output", "data/r1/daily_market_latest.json", "--reuse-exact-complete"]
    if os.environ["PROFILE"] == "daily":
        snapshot.extend(["--themes", "config/r1_v02_themes.json"])
    benchmark = [sys.executable, "-m", "r1.benchmark_market", "--date", target]
    for command in (snapshot, benchmark):
        status = run_with_retries(command)
        if status == 75:
            print(f"::notice::Official inputs for {target} are pending; publication deferred.")
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
                output.write("ready=false\n")
            return
        if status:
            raise SystemExit(status)
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        output.write("ready=true\n")


if __name__ == "__main__":
    main()
