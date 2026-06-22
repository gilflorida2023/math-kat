"""Command-line interface for Math-KAT."""

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .exceptions import VerificationError, ManifestError, GeneratorError
from .generator import Bound, get_generator, list_sequences
from .manifest import (
    Manifest,
    VerificationTier,
    default_manifest,
    load_index,
    write_index,
)
from .verifier import StreamingVerifier, ascii_integer_lf, bfile_index_value_lf
from .formatters import FORMATTERS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="math-kat",
        description="Streaming cryptographic verification for mathematical sequences",
    )
    parser.add_argument(
        "--version", action="version", version=f"math-kat {__version__}"
    )

    sub = parser.add_subparsers(dest="command", required=True)

    # verify
    v = sub.add_parser("verify", help="Verify a sequence against a manifest tier")
    v.add_argument("sequence", nargs="?", help="OEIS ID (e.g., A000040)")
    v.add_argument(
        "--manifest", "-m",
        default="manifests",
        help="Manifest directory or file",
    )
    v.add_argument(
        "--tier", "-t",
        default="ci_smoke",
        help="Verification tier to use (default: ci_smoke)",
    )
    v.add_argument(
        "--stdin", action="store_true",
        help="Read terms from stdin instead of using a generator",
    )
    v.add_argument(
        "--format", "-f",
        choices=list(FORMATTERS.keys()),
        default="ascii_integer_lf",
        help="Output format (default: ascii_integer_lf)",
    )
    v.add_argument(
        "--verbose", action="store_true",
        help="Show checkpoint hashes",
    )

    # generate-manifest
    g = sub.add_parser(
        "generate-manifest", aliases=["gen"],
        help="Generate a manifest for a sequence",
    )
    g.add_argument("sequence", help="OEIS ID (e.g., A000040)")
    g.add_argument(
        "--tier", "-t",
        action="append",
        nargs=3,
        metavar=("NAME", "TYPE", "VALUE"),
        help="Add a tier: name bound_type bound_value (e.g., ci_smoke count 1000)",
    )
    g.add_argument(
        "--checkpoint-interval",
        type=int,
        default=0,
        help="Emit checkpoint hashes every N terms (0 = disabled)",
    )
    g.add_argument(
        "--format", "-f",
        choices=list(FORMATTERS.keys()),
        default="ascii_integer_lf",
        help="Output format (default: ascii_integer_lf)",
    )
    g.add_argument(
        "--outdir", "-o",
        default="manifests",
        help="Output directory for manifest (default: manifests/)",
    )
    g.add_argument(
        "--stdin",
        action="store_true",
        help="Read terms from stdin (instead of using built-in generator)",
    )

    # list
    l = sub.add_parser("list", help="List available sequences or tiers")
    l.add_argument("sequence", nargs="?", help="OEIS ID to show tiers for")
    l.add_argument(
        "--manifest", "-m",
        default="manifests",
        help="Manifest directory",
    )

    # check
    c = sub.add_parser("check", help="Check manifest integrity and consistency")
    c.add_argument(
        "--manifest", "-m",
        default="manifests",
        help="Manifest directory",
    )
    c.add_argument("sequence", nargs="?", help="OEIS ID to check")

    return parser


def cmd_verify(args: argparse.Namespace):
    formatter = FORMATTERS.get(args.format, ascii_integer_lf)

    if args.stdin or not args.sequence:
        # Read from stdin
        verifier = StreamingVerifier(
            expected_hash="",
            formatter=formatter,
            checkpoint_interval=0,
        )
        for line in sys.stdin:
            line = line.strip()
            if line:
                try:
                    verifier.feed(int(line))
                except ValueError:
                    continue
        result = verifier.finalize()
        print(result.computed_hash)
        return

    # Load the manifest
    manifest_path = Path(args.manifest)
    oeis_id = args.sequence.upper()

    if manifest_path.is_file():
        manifest = Manifest.load(manifest_path)
    else:
        manifest_path = manifest_path / f"{oeis_id}.json"
        if not manifest_path.exists():
            print(f"Manifest not found: {manifest_path}", file=sys.stderr)
            raise ManifestError(f"Manifest not found: {manifest_path}")
        manifest = Manifest.load(manifest_path)

    # Find the tier
    tier_entry = None
    for t in manifest.verification_tiers:
        if t.tier == args.tier:
            tier_entry = t
            break
    if not tier_entry:
        available = [t.tier for t in manifest.verification_tiers]
        print(
            f'Tier "{args.tier}" not found for {oeis_id}. '
            f"Available: {available}",
            file=sys.stderr,
        )
        raise ManifestError(f"Tier not found: {args.tier}")

    # Generate and verify
    gen = get_generator(oeis_id)
    if not gen:
        print(f"No built-in generator for {oeis_id}", file=sys.stderr)
        raise GeneratorError(f"Unknown sequence: {oeis_id}")

    bound = Bound.from_tier_json(tier_entry.bound.to_dict())
    verifier = StreamingVerifier(
        expected_hash=tier_entry.sha256,
        formatter=formatter,
        checkpoint_interval=args.checkpoint_interval if hasattr(args, "checkpoint_interval") else 0,
    )

    result = verifier.feed_stream(gen.generate(bound))

    if result.matched:
        print(f"OK: {oeis_id} tier={args.tier} "
              f"terms={result.terms_processed} "
              f"sha256={result.computed_hash}")
    else:
        print(f"FAIL: {oeis_id} tier={args.tier} "
              f"terms={result.terms_processed}",
              file=sys.stderr)
        print(f"  expected: {result.expected_hash}", file=sys.stderr)
        print(f"  got:      {result.computed_hash}", file=sys.stderr)
        if result.checkpoints:
            print("  checkpoints:", file=sys.stderr)
            for n, h in result.checkpoints.items():
                print(f"    term {n}: {h}", file=sys.stderr)
        raise VerificationError("Hash mismatch")

    if args.verbose and result.checkpoints:
        print("Checkpoints:")
        for n, h in result.checkpoints.items():
            print(f"  term {n}: {h}")


def cmd_generate_manifest(args: argparse.Namespace):
    oeis_id = args.sequence.upper()
    formatter = FORMATTERS.get(args.format, ascii_integer_lf)

    if args.stdin:
        # Read terms from stdin
        all_terms = []
        for line in sys.stdin:
            line = line.strip()
            if line:
                try:
                    all_terms.append(int(line))
                except ValueError:
                    continue

        man = default_manifest(oeis_id, f"Custom sequence {oeis_id}",
                                formatting_spec=args.format)
        if args.tier:
            for name, bound_type, bound_val in args.tier:
                bound = Bound(type=bound_type, value=int(bound_val))
                verifier = StreamingVerifier(formatter=formatter,
                                              checkpoint_interval=args.checkpoint_interval)
                for t in all_terms[:bound.value if bound.type == "count" else None]:
                    verifier.feed(t)
                result = verifier.finalize()
                total = min(len(all_terms), bound.value) if bound.type == "count" else len(all_terms)
                man.verification_tiers.append(VerificationTier(
                    tier=name,
                    bound=bound,
                    sha256=result.computed_hash,
                    total_terms=total,
                ))
                man.checkpoint_hashes.update(result.checkpoints)
    else:
        gen = get_generator(oeis_id)
        if not gen:
            print(f"No built-in generator for {oeis_id}. "
                  f"Use --stdin to provide terms manually.",
                  file=sys.stderr)
            raise GeneratorError(f"Unknown sequence: {oeis_id}")

        man = default_manifest(oeis_id, gen.name,
                                formatting_spec=gen.formatting_spec,
                                offset=gen.offset)

        if not args.tier:
            print("No tiers specified. Use -t name type value",
                  file=sys.stderr)
            return

        for name, bound_type, bound_val in args.tier:
            bound = Bound(type=bound_type, value=int(bound_val))
            verifier = StreamingVerifier(
                formatter=formatter,
                checkpoint_interval=args.checkpoint_interval,
            )
            result = verifier.feed_stream(gen.generate(bound))

            man.verification_tiers.append(VerificationTier(
                tier=name,
                bound=bound,
                sha256=result.computed_hash,
                total_terms=result.terms_processed,
            ))
            man.checkpoint_hashes.update(result.checkpoints)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    outpath = outdir / f"{oeis_id}.json"
    man.save(outpath)
    write_index(outdir)
    print(f"Manifest written: {outpath}")
    if man.checkpoint_hashes:
        print(f"Checkpoints: {len(man.checkpoint_hashes)} entries")


def cmd_list(args: argparse.Namespace):
    if args.sequence:
        oeis_id = args.sequence.upper()
        manifest_path = Path(args.manifest) / f"{oeis_id}.json"
        if not manifest_path.exists():
            print(f"Manifest not found: {manifest_path}", file=sys.stderr)
            raise ManifestError(f"Manifest not found: {manifest_path}")
        manifest = Manifest.load(manifest_path)
        print(f"Sequence: {manifest.oeis_id} - {manifest.sequence_name}")
        print(f"  Offset: {manifest.offset}")
        print(f"  Format: {manifest.formatting_spec}")
        print(f"  Tiers:")
        for t in manifest.verification_tiers:
            bound_str = f"{t.bound.type}={t.bound.value}"
            print(f"    {t.tier:20s} {bound_str:25s} {t.total_terms:>8d} terms  "
                  f"sha256={t.sha256[:16]}...")
    else:
        seqs = list_sequences()
        idx = load_index(args.manifest)
        if seqs:
            print("Built-in generators:")
            for oid, name in seqs:
                print(f"  {oid}: {name}")
        if idx:
            print("\nManifest index:")
            print(f"  {'OEIS ID':8s} {'Sequence':25s} {'Tier':15s} {'Bound':20s} "
                  f"{'Terms':>8s}  SHA256")
            print(f"  {'-'*8} {'-'*25} {'-'*15} {'-'*20} {'-'*8}  {'-'*16}")
            for entry in sorted(idx, key=lambda x: (x["oeis_id"], x["tier"])):
                bound_str = f"{entry['bound']['type']}={entry['bound']['value']}"
                print(f"  {entry['oeis_id']:8s} {entry['sequence_name'][:25]:25s} "
                      f"{entry['tier']:15s} {bound_str:20s} "
                      f"{entry['total_terms']:>8d}  {entry['sha256'][:16]}...")
        if not seqs and not idx:
            print("No sequences or manifests found.")


def cmd_check(args: argparse.Namespace):
    manifest_dir = Path(args.manifest)

    if args.sequence:
        oeis_id = args.sequence.upper()
        paths = [manifest_dir / f"{oeis_id}.json"]
    else:
        paths = sorted(manifest_dir.glob("A*.json"))

    all_ok = True
    for mpath in paths:
        if mpath.name == "index.json":
            continue
        try:
            manifest = Manifest.load(mpath)
            print(f"{manifest.oeis_id}: OK ({len(manifest.verification_tiers)} tiers)")
        except (json.JSONDecodeError, KeyError) as e:
            print(f"{mpath.name}: FAIL - {e}", file=sys.stderr)
            all_ok = False

    if not all_ok:
        raise ManifestError("Manifest integrity check failed")


def main():
    # Allow arbitrary integer string conversion (required for large
    # sequences like A000045, A000108, A000142 at dev+ tiers).
    import sys as _sys
    _sys.set_int_max_str_digits(0)

    parser = build_parser()
    args = parser.parse_args()

    commands = {
        "verify": cmd_verify,
        "generate-manifest": cmd_generate_manifest,
        "gen": cmd_generate_manifest,
        "list": cmd_list,
        "check": cmd_check,
    }

    handler = commands.get(args.command)
    if handler:
        try:
            handler(args)
        except (ManifestError, VerificationError, GeneratorError) as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
