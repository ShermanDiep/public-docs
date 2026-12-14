"""Run a suite on the isolated sample. Only the ui command starts a simulator."""
import argparse
from pathlib import Path
from capture import capture

if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("kind", choices=["logic", "ui"])
    arg.add_argument("app", type=Path)
    arg.add_argument("out", type=Path)
    arg.add_argument("--runtime", default="com.apple.CoreSimulator.SimRuntime.iOS-26-4")
    arg.add_argument("--device", default="com.apple.CoreSimulator.SimDeviceType.iPhone-16")
    args = arg.parse_args()
    capture(args.kind, args.out, args.app.resolve(), runtime=args.runtime, device=args.device)
