"""Custom exceptions for Math-KAT."""


class MathKatError(Exception):
    """Base exception for Math-KAT."""


class VerificationError(MathKatError):
    """Hash mismatch during verification."""


class ManifestError(MathKatError):
    """Invalid or missing manifest."""


class GeneratorError(MathKatError):
    """Generator failure."""
