# Fonts

Self-hosted so both CSPs (`font-src 'self'`) hold and no third party sees a visitor.
Latin subsets, as served by Google Fonts on 2026-12-06.

| File | Family | Licence | Bytes |
| --- | --- | --- | --- |
| `archivo-var.woff2` | Archivo, variable `wght` 100–900 and `wdth` 62–125 | SIL OFL 1.1 (Omnibus-Type) | 90,096 |
| `jetbrains-mono-var.woff2` | JetBrains Mono, variable `wght` 100–800 | SIL OFL 1.1 (JetBrains) | 40,480 |

`css/tokens.css` declares the faces. The registry bundles its own copies through Vite when it
imports that file.
