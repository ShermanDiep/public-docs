"""Re-run a fixed Phase 7 example on an isolated copy. UI uses a new temporary device."""
import argparse
from pathlib import Path
from capture import capture
from prepare import prepare

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sample", choices=("partial", "repair"))
    p.add_argument("kind", choices=("logic", "ui"))
    p.add_argument("output", type=Path, help="New output directory outside the sample")
    p.add_argument("--runtime", default="com.apple.CoreSimulator.SimRuntime.iOS-26-4")
    p.add_argument("--device", default="com.apple.CoreSimulator.SimDeviceType.iPhone-16")
    args = p.parse_args()
    folder = args.output.resolve()
    from capture import APP
    if folder.is_relative_to(APP.resolve()):
        p.error("Choose a separate directory")
    folder.mkdir(parents=True, exist_ok=False)
    candidate = folder / "candidate"
    print("Candidate", prepare(args.sample, candidate), flush=True)
    capture(args.kind, folder / "run", app=candidate, runtime=args.runtime, device=args.device)
