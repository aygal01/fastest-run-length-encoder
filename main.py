from sys import stdin, stdout


def main():
    data = stdin.buffer.read()
    if data.endswith(b"\n"):
        data = data[:-1]
        if data.endswith(b"\r"):
            data = data[:-1]
    n = len(data)
    if n >= 10000:
        # Pick a strategy from three 256-byte samples (start / middle /
        # end): how often a byte repeats its predecessor decides which
        # loop wins.
        sample = data[:256] + data[n // 2:n // 2 + 256] + data[-256:]
        repeats = 0
        prev = -1
        for c in sample:
            if c == prev:
                repeats += 1
            prev = c
        if repeats < 46 or repeats > 730:
            # Verify exactly before committing to a specialised path:
            # XORing the input (as one big integer) with itself shifted by
            # one byte leaves a zero byte wherever a byte repeats its
            # predecessor. All of that runs in C.
            x = int.from_bytes(data, "big")
            diff = (x ^ (x >> 8)).to_bytes(n, "big")
            exact_repeats = diff.count(0)
            if exact_repeats * 14 < n:
                # Few runs: stretches of singletons are interleaved with
                # b"1" in C via slice assignment, and the rare real runs
                # are located with bytes.find over the zero bytes above;
                # Python only touches one item per run.
                parts = []
                append_part = parts.append
                find = diff.find
                pos = 0
                i = find(0, 1)
                while i != -1:
                    start = i - 1
                    end = i + 1
                    j = find(0, end)
                    while j == end:
                        end += 1
                        j = find(0, end)
                    if start > pos:
                        seg = data[pos:start]
                        buf = bytearray(len(seg) * 2)
                        buf[::2] = seg
                        buf[1::2] = b"1" * len(seg)
                        append_part(buf)
                    append_part(data[start:start + 1]
                                + str(end - start).encode())
                    pos = end
                    i = j
                if pos < n:
                    seg = data[pos:]
                    buf = bytearray(len(seg) * 2)
                    buf[::2] = seg
                    buf[1::2] = b"1" * len(seg)
                    append_part(buf)
                stdout.buffer.write(b"".join(parts) + b"\n")
                return
            if exact_repeats * 20 > n * 19:
                # Very long runs: itertools.groupby scans in C and Python
                # only touches one item per run.
                from itertools import groupby

                stdout.buffer.write(
                    b"".join(
                        bytes((k,)) + str(len(list(g))).encode()
                        for k, g in groupby(data)
                    )
                    + b"\n"
                )
                return
    out = bytearray()
    append = out.append
    prev = -1
    count = 0
    for c in data:
        if c == prev:
            count += 1
        else:
            if count:
                append(prev)
                if count < 10:
                    append(48 + count)
                elif count < 100:
                    append(48 + count // 10)
                    append(48 + count % 10)
                else:
                    out += str(count).encode()
            prev = c
            count = 1
    if count:
        append(prev)
        if count < 10:
            append(48 + count)
        elif count < 100:
            append(48 + count // 10)
            append(48 + count % 10)
        else:
            out += str(count).encode()
    append(10)
    stdout.buffer.write(out)


main()
