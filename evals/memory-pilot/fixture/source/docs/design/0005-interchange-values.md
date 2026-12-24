# Interchange values

Status: Accepted. Replaces the Decimal strings used by the first billing exports.

Context: Modules hand amounts to each other, and early code mixed Decimal, strings, and floats.

Decision: A value that crosses a module boundary is a plain integer in the smallest unit. Money is whole cents. Decimal and float appear only inside presentation code.

Consequences: Callers never receive binary floating point or text amounts. Older exports keep their format until they are rewritten.
