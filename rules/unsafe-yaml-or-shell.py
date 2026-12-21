import os
import subprocess

import yaml


def bad(text, name):
    # ruleid: unsafe-yaml-or-shell
    yaml.load(text, Loader=yaml.Loader)
    # ruleid: unsafe-yaml-or-shell
    yaml.load(text, Loader=yaml.FullLoader)
    # ruleid: unsafe-yaml-or-shell
    yaml.unsafe_load(text)
    # ruleid: unsafe-yaml-or-shell
    subprocess.run(f"tar czf {name}.tgz data/", shell=True)
    # ruleid: unsafe-yaml-or-shell
    os.system("rm -rf " + name)


def good(text, name):
    # ok: unsafe-yaml-or-shell
    yaml.safe_load(text)
    # ok: unsafe-yaml-or-shell
    yaml.load(text, Loader=yaml.SafeLoader)
    # ok: unsafe-yaml-or-shell
    subprocess.run(["tar", "czf", f"{name}.tgz", "data/"], check=True)
    # ok: unsafe-yaml-or-shell
    subprocess.run(["ls"], shell=False)
