# Fonts

Self-hosted so both CSPs (`font-src 'self'`) hold and no third party sees a visitor.

These are the same three files the studio self-hosts, copied byte for byte from
`cohdl-ai/apps/studio/app/fonts/` (develop `3ddc7149`), so code and UI are set in one
face on cohdl.org, the registry and the studio. Latin subsets. Licence texts beside them.

| File | Family | Licence | Bytes | sha256 (first 12) |
| --- | --- | --- | --- | --- |
| `ibm-plex-sans.woff2` | IBM Plex Sans, variable `wght` 100–700 | SIL OFL 1.1 (IBM) | 45,712 | `e2291e842cf5` |
| `ibm-plex-mono-400.woff2` | IBM Plex Mono Regular | SIL OFL 1.1 (IBM) | 14,708 | `08949f728dc5` |
| `ibm-plex-mono-500.woff2` | IBM Plex Mono Medium | SIL OFL 1.1 (IBM) | 14,888 | `01d285447409` |

75,308 bytes in all. The subset has no proportional-figure, small-cap or arrow glyphs:
figures are tabular by default (every digit is 600 units wide), and `→` is not in either
face, so pages use `›` (U+203A), which is.

`css/tokens.css` declares the faces. The registry bundles its own copies through Vite when
it imports that file.
