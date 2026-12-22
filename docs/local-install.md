# Install from the local Forgejo

!!! warning "Local installation, not for public users"
    This page is for the owner's workstation and the homelab. Everyone else installs from PyPI
    (`pip install tesserae-utils`, see the [Home](index.md) page).

## What this page is

The local Forgejo (in a browser: `http://forgejo.home.arpa`) serves tagged releases of
`tesserae-utils` (wheel, sdist, compiled file) and **dev builds** from its package registry. Forgejo
needs a login for everything, so every command below needs a token. `tesserae-utils` is pure Python
with no dependencies (Pillow is optional), so one install line is the whole chain. Use **uv** for all
of it.

Last checked: 2026-12-21 with `tesserae-utils` 0.2.2 (release) and 0.2.3.dev1 (dev build), uv on
Python 3.14.10.

## One-time setup

1. In Forgejo: avatar, *Settings*, *Applications*, *Generate new token*. Give it **both** scopes
   `read:package` and `read:repository`. Copy it once.
2. Put it in `~/.netrc` (the file may not exist yet), then lock it down:

   ```text
   machine 192.168.4.202 login YOUR_USER password YOUR_TOKEN
   ```

   ```sh
   chmod 600 ~/.netrc
   ```

   Replace `YOUR_USER` and `YOUR_TOKEN`. Never put the token in a page, a script, a repo or your shell
   history. Check that no `NETRC` variable overrides the file: `echo $NETRC` must print an empty line.
3. Create the shared venv (not the home root `~/.venv`, not the system Python). The path below is the
   owner's layout; it is an example, use any absolute path you prefer:

   ```sh
   uv venv --python 3.14+gil /home/phil/Projects/pyDev/pyEnvs/tesserae-venv
   source /home/phil/Projects/pyDev/pyEnvs/tesserae-venv/bin/activate
   ```

   `3.14+gil` asks for the normal build; plain `3.14` may pick the free-threaded one.

## Install a tagged release

Release files are on `http://forgejo.home.arpa/phil/tess-utils/releases` (browser). To download with
the command line, keep the token in an environment variable you set yourself
(`read -rs FORGEJO_TOKEN; export FORGEJO_TOKEN`):

```sh
curl -fO -H "Authorization: token $FORGEJO_TOKEN" \
  http://192.168.4.202:3000/phil/tess-utils/releases/download/v0.2.2/tesserae_utils-0.2.2-py3-none-any.whl
uv pip install tesserae_utils-0.2.2-py3-none-any.whl
```

## Install the latest dev build

```sh
uv pip install --index-strategy unsafe-best-match --allow-insecure-host 192.168.4.202 \
  --prerelease allow \
  --index http://192.168.4.202:3000/api/packages/tesserae/pypi/simple tesserae-utils
```

For the image functions install `tesserae-utils[image]` instead (Pillow comes from PyPI, which is
why the index strategy above matters). Always use the address form of the index URL, as written:
the registry links its files on the same address, so one `~/.netrc` entry covers both.

## Check what you got

```sh
python -c "import tess_utils, importlib.metadata as m; print(tess_utils.__version__, m.version('tesserae-utils'))"
```

Both numbers are the same; a dev build ends in `.devN`. The newest published version is on the
registry package page: `http://forgejo.home.arpa/phil/-/packages` (browser, logged in).

## First run

A library, so one line is the whole test:

```sh
python -c "from tess_utils import parse_color; print(parse_color('#f80'))"   # (255, 136, 0, 255)
```

## Upgrade

Run the dev-build command again with `--upgrade`. For a release, download the newer wheel and install
it. A dev build of the next patch (`0.2.3.dev1`) sorts above the last release (`0.2.2`).

## Go back to PyPI

```sh
uv pip install --reinstall --default-index https://pypi.org/simple "tesserae-utils==0.2.2"
```

Use the version you want. To remove the venv completely, use its absolute path, for example
`rm -rf -- /home/phil/Projects/pyDev/pyEnvs/tesserae-venv` (the example path above; check it with `ls /home/phil/Projects/pyDev/pyEnvs/tesserae-venv/bin/python` first).

## Troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| `has no wheels with a free-threading compatible ABI tag` | The venv is the free-threaded Python. Recreate it with `uv venv --python 3.14+gil`. (`tesserae-utils` itself is pure Python and installs on both; packages with compiled parts do not.) |
| uv installs an older version, or does not see `.devN` | Add `--index-strategy unsafe-best-match` (the package also exists on PyPI, and without it uv stops at the first index that has it) and `--prerelease allow`. |
| `401 Unauthorized` on `.../api/packages/tesserae/pypi/simple/...` | The token lacks `read:package`, or `~/.netrc` has the wrong user, token or host. A token with only `read:repository` gets this. |
| `401 Unauthorized` on a `/files/` URL | The index was given by name (`forgejo.home.arpa`). Use the address form shown above everywhere. |
| `403` on a release file; the downloaded file is 18 bytes and says `scopedAccessCheck` | The token has only `read:package`. Add `read:repository`. |
| An HTTP (not HTTPS) refusal from your uv version | The registry is plain HTTP on the LAN; the commands pass `--allow-insecure-host 192.168.4.202` for that. The uv used for this page (2026-12-21) also worked without it, so a refusal message is not documented here. |
| netrc seems ignored; `git push` gives `403` | A stray `NETRC` environment variable points elsewhere. `echo $NETRC`; `unset NETRC`. |
| pip: `401` from the index | pip reads the same `~/.netrc` and worked in a test with `--trusted-host 192.168.4.202`, but this page documents uv only. |
| `409` / `package file already exists` when publishing | A published dev version can never be overwritten. Publish the next `N`. |

## For maintainers: how to publish a dev build

Dev builds are `X.Y.(Z+1).devN` on the current minor line, built from `main`, never a tag and never
PyPI. Use a new `N` each time. The version is set in a throwaway copy so the repository keeps the
released number:

```sh
rm -rf /tmp/tu-dev && git archive HEAD --prefix=tu-dev/ | tar -x -C /tmp && cd /tmp/tu-dev
sed -i 's/^__version__ = ".*"/__version__ = "0.2.3.dev2"/' src/tess_utils/__init__.py
uv build --out-dir dist
UV_PUBLISH_USERNAME=YOUR_USER UV_PUBLISH_PASSWORD="$(cat PACKAGE_TOKEN_FILE)" \
  uv publish --allow-insecure-host 192.168.4.202 \
  --publish-url http://192.168.4.202:3000/api/packages/tesserae/pypi dist/*
```

The token needs `write:package`. Verify in a fresh venv with the install command and the version
check above.
