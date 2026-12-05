// Plain POSIX tar reader — the upload format the cohdl CLI produces
// (uncompressed, per RFC-030's ".tar.gz (or equivalent)"; see
// src/registry.rs::pack_tar). Path-traversal-safe: entries must be
// relative, `..`-free paths.

/// One 512-byte header, decoded. `null` for the all-zero end-of-archive block.
export interface TarHeader {
  name: string;
  size: number;
  /// True for a regular file (typeflag `'0'` or NUL).
  file: boolean;
}

export function parseTarHeader(header: Uint8Array): TarHeader | null {
  if (header.length !== 512) throw new Error("malformed tar: short header");
  if (header.every((b) => b === 0)) return null; // end-of-archive
  const dec = new TextDecoder();
  const nameField = header.subarray(0, 100);
  const nameEnd = nameField.indexOf(0);
  let name = dec.decode(nameField.subarray(0, nameEnd < 0 ? 100 : nameEnd));
  // ustar prefix field (long paths).
  const prefixField = header.subarray(345, 500);
  const prefixEnd = prefixField.indexOf(0);
  const prefix = dec.decode(prefixField.subarray(0, prefixEnd < 0 ? 155 : prefixEnd));
  if (prefix.length > 0) name = `${prefix}/${name}`;

  const sizeField = dec.decode(header.subarray(124, 136)).split("\0")[0].trim();
  const size = parseInt(sizeField, 8);
  if (Number.isNaN(size)) throw new Error("malformed tar: bad size field");
  const kind = header[156];
  const file = kind === 0x30 /* '0' */ || kind === 0;
  if (file && (name.startsWith("/") || name.split("/").some((seg) => seg === ".." || seg === ""))) {
    throw new Error(`tar entry \`${name}\` escapes the target`);
  }
  return { name, size, file };
}

export function readTar(data: Uint8Array): Map<string, Uint8Array> {
  const out = new Map<string, Uint8Array>();
  let off = 0;
  while (off + 512 <= data.length) {
    const header = parseTarHeader(data.subarray(off, off + 512));
    if (!header) break;
    off += 512;
    if (header.file) {
      if (off + header.size > data.length) throw new Error("truncated tar entry");
      out.set(header.name, data.slice(off, off + header.size));
    }
    off += Math.ceil(header.size / 512) * 512;
  }
  return out;
}

/// A regular file's place in the archive: `offset` is where its CONTENT
/// starts (its header is the 512 bytes before), so a later reader can fetch
/// exactly those bytes with a ranged read.
export interface TarEntry {
  name: string;
  offset: number;
  size: number;
}

export interface TarWalk {
  /// Every regular file, in archive order.
  entries: TarEntry[];
  /// The contents of the entries `keep` asked for — and only those.
  kept: Map<string, Uint8Array>;
  /// Bytes pulled off the stream (the honest cost of the walk).
  bytesRead: number;
}

/// Walk a tar arriving as a stream, retaining only the entries `keep` selects.
///
/// What this bounds is MEMORY, not I/O: a tar has no index, so finding every
/// entry means reading every header, and the headers are interleaved with
/// the content. The whole archive is pulled off the stream; what is held at
/// once is one chunk plus the kept entries. (`readTar` instead holds the
/// buffered archive and a copy of every entry: about twice the tar size.)
export async function walkTarStream(
  stream: ReadableStream<Uint8Array>,
  keep: (name: string, size: number) => boolean,
): Promise<TarWalk> {
  const reader = stream.getReader();
  let chunk: Uint8Array = new Uint8Array(0);
  let chunkPos = 0;
  let pos = 0; // absolute archive offset of the next unread byte
  let done = false;

  // Copy exactly `n` bytes into `into` (or discard them when `into` is null).
  // Returns false at a clean end of stream before any byte was taken.
  const take = async (n: number, into: Uint8Array | null): Promise<boolean> => {
    let got = 0;
    while (got < n) {
      if (chunkPos >= chunk.length) {
        if (done) {
          if (got === 0) return false;
          throw new Error("truncated tar entry");
        }
        const r = await reader.read();
        if (r.done) {
          done = true;
          continue;
        }
        chunk = r.value;
        chunkPos = 0;
        continue;
      }
      const step = Math.min(n - got, chunk.length - chunkPos);
      if (into) into.set(chunk.subarray(chunkPos, chunkPos + step), got);
      chunkPos += step;
      got += step;
      pos += step;
    }
    return true;
  };

  const entries: TarEntry[] = [];
  const kept = new Map<string, Uint8Array>();
  const headerBuf = new Uint8Array(512);
  try {
    for (;;) {
      if (!(await take(512, headerBuf))) break; // stream ended without the zero block
      const header = parseTarHeader(headerBuf);
      if (!header) break;
      const padded = Math.ceil(header.size / 512) * 512;
      if (header.file) {
        entries.push({ name: header.name, offset: pos, size: header.size });
        if (keep(header.name, header.size)) {
          const content = new Uint8Array(header.size);
          if (header.size > 0 && !(await take(header.size, content))) {
            throw new Error("truncated tar entry");
          }
          kept.set(header.name, content);
          if (padded > header.size && !(await take(padded - header.size, null))) {
            throw new Error("truncated tar entry");
          }
          continue;
        }
      }
      if (padded > 0 && !(await take(padded, null))) throw new Error("truncated tar entry");
    }
  } finally {
    // Never drain the rest after the end block; release the R2 stream.
    await reader.cancel().catch(() => {});
  }
  return { entries, kept, bytesRead: pos };
}
