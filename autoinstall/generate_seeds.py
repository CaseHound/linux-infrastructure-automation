#!/usr/bin/env python3
"""Build a separate NoCloud seed ISO for each new Ubuntu guest."""
import argparse
import getpass
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml


def hostname(value: str) -> str:
    if not re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", value):
        raise argparse.ArgumentTypeError("Use a single valid DNS hostname (1–63 characters).")
    return value.lower()


def render_seed(host: str, password_hash: str) -> tuple[str, str]:
    host = hostname(host)
    if not re.fullmatch(r"\$6\$[./A-Za-z0-9]{1,16}\$[./A-Za-z0-9]{86}", password_hash):
        raise ValueError("Expected a complete SHA-512 crypt password hash.")
    config = {
        "autoinstall": {
            "version": 1,
            "locale": "en_US.UTF-8",
            "identity": {"hostname": host, "username": "student", "password": password_hash},
            "ssh": {"install-server": True, "allow-pw": True},
            "network": {"version": 2, "ethernets": {
                "dhcp-interface": {"match": {"name": "en*"}, "dhcp4": True}
            }},
            "storage": {"layout": {"name": "direct"}},
            "updates": "all",
        }
    }
    meta = {"instance-id": f"{host}-autoinstall", "local-hostname": host}
    return "#cloud-config\n" + yaml.safe_dump(config, sort_keys=False), yaml.safe_dump(meta)


def build_iso(host: str, password: str, output: Path) -> None:
    target = output / f"{host}-seed.iso"
    if target.exists():
        raise FileExistsError(f"Will not overwrite existing seed: {target}")
    hashed = subprocess.check_output(
        ["openssl", "passwd", "-6", "-stdin"],
        input=password + "\n", text=True,
    ).strip()
    user_data, meta_data = render_seed(host, hashed)
    with tempfile.TemporaryDirectory() as temp:
        seed = Path(temp)
        for name, content in (("user-data", user_data), ("meta-data", meta_data)):
            path = seed / name
            path.write_text(content, encoding="utf-8")
            path.chmod(0o600)
        # Build privately first so a failed run cannot leave a partial output ISO.
        image = seed / "seed.iso"
        subprocess.run(["xorriso", "-as", "mkisofs", "-V", "CIDATA",
                        "-o", str(image), "-J", "-r", "user-data", "meta-data"],
                       cwd=seed, check=True)
        with image.open("rb") as source, target.open("xb") as destination:
            target.chmod(0o600)
            shutil.copyfileobj(source, destination)
    print(f"Created {target}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hosts", nargs="+", type=hostname)
    parser.add_argument("--output", type=Path, default=Path("output"))
    args = parser.parse_args()
    if len(set(args.hosts)) != len(args.hosts):
        parser.error("Hostnames must be unique.")
    for dependency in ("openssl", "xorriso"):
        if not shutil.which(dependency):
            parser.error(f"Required command not found: {dependency}")
    args.output.mkdir(mode=0o700, parents=True, exist_ok=True)
    for host in args.hosts:
        if (args.output / f"{host}-seed.iso").exists():
            parser.error(f"Seed for {host} already exists. Choose a new output directory.")
    password = getpass.getpass("Lab student password: ")
    if len(password) < 12:
        parser.error("Use a password of at least 12 characters.")
    if password != getpass.getpass("Confirm password: "):
        parser.error("Passwords do not match.")
    for host in args.hosts:
        build_iso(host, password, args.output.resolve())


if __name__ == "__main__":
    main()
