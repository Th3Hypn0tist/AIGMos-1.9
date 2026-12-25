"""Offline owner fixture for launch selection and interactive Coder setup."""
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory
from AIGMos import select_launch, selected_coder_root, remember_coder_root
from development.coderunner.expose import configure_console


def main():
    with TemporaryDirectory() as directory:
        base = Path(directory)
        source = base / "source"
        source.mkdir()
        root = base / "instance"
        args = Namespace(root=None, profile=None, initialize=False)

        def unexpected(prompt):
            raise AssertionError("Unexpected prompt: " + prompt)

        assert select_launch(args, False, source, unexpected) == (source, "local", False)
        choices = iter(("2", str(root)))
        assert select_launch(args, True, source, lambda _: next(choices)) == (root, "coder", True)
        assert selected_coder_root(source) is None
        (root / "config").mkdir(parents=True)
        for name in ("config", "coder"):
            (root / "config" / (name + ".json")).write_text("{}", encoding="utf-8")
        remember_coder_root(source, root)
        assert selected_coder_root(source) == root
        assert select_launch(args, True, source, unexpected) == (root, "coder", False)
        assert select_launch(Namespace(root=None, profile="local", initialize=False),
                             True, source, unexpected) == (source, "local", False)
        assert select_launch(Namespace(root=str(root), profile=None, initialize=False),
                             True, source, unexpected) == (root, "coder", False)
        remember_coder_root(source, root)
        (source / ".aigmos-instance").unlink()
        (source / "config").mkdir()
        (source / "config/config.json").write_text("{}", encoding="utf-8")
        assert select_launch(args, True, source, unexpected) == (source, "local", False)
        choices = iter((str(root),))
        assert select_launch(Namespace(root=None, profile="coder", initialize=False),
                             True, source, lambda _: next(choices)) == (root, "coder", True)

        class Inventory:
            def __init__(self, *, port, mode):
                assert port == 11434 and mode == "generate"
            def installed(self):
                return {("a:latest", "a" * 64): {}, ("b:latest", "b" * 64): {}}

        choices = iter(("", "2", "192.0.2.10", "", "8443", "/tmp/cert", "/tmp/key"))
        configure_console(args, lambda _: next(choices), lambda _: None, Inventory)
        assert args.model == "b:latest" and args.digest == "b" * 64
        assert args.bind == args.host == "192.0.2.10" and args.port == 8443
        assert args.initialize is True

    print("CODER LAUNCH | OK")


if __name__ == "__main__":
    main()
