# Money at module boundaries

Status: Accepted

Decision: Module boundaries represent money as integer cents.

Consequences: Callers avoid binary floating point, while presentation code converts explicitly.
