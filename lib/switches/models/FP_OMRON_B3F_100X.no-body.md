# FP_OMRON_B3F_100X — no body

The land `FP_OMRON_B3F_100X` carries no 3D model yet.

- Reason: The drawing dimensions the moulded body (6 x 6 mm, 3.4 mm tall) and the terminals' 6.5 x 4.5 mm pitch with 3.5 mm leads, but no single envelope it prints covers both: a body-only box would stop at the terminal shoulder and understate the part's height, while a box that reaches the board needs a lead width the sheet does not give anywhere (it dimensions the 0.3 mm thickness only). KiCad ships a body for this footprint, but its bounding box spans the leads' full 7.7 mm outer width and drops 3.5 mm below the board plane, so it would need an invented height range and a board-plane offset to pass `tools/check_models.py`. Left unmodelled rather than guessed; the review board shows the pads and courtyard only.
