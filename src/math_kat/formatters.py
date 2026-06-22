"""Output formatters for sequence verification."""

from .verifier import ascii_integer_lf, bfile_index_value_lf

FORMATTERS = {
    "ascii_integer_lf": ascii_integer_lf,
    "bfile_index_value_lf": bfile_index_value_lf,
}
