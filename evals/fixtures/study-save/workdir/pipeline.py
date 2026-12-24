"""Small log pipeline built from generators."""


def read_lines(path):
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            yield line.rstrip("\n")


def parse(lines):
    for line in lines:
        if not line or line.startswith("#"):
            continue
        level, _, message = line.partition(" ")
        yield {"level": level, "message": message}


def only(level, records):
    return (record for record in records if record["level"] == level)


def counter():
    total = 0
    while True:
        step = yield total
        total += step if step is not None else 1


def run(path, level="ERROR"):
    return list(only(level, parse(read_lines(path))))
