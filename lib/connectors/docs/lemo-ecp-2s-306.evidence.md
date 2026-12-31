# LEMO ECP.2S.306.CLV · H15 installation

Use this part when the panel and fixture hold the socket axis **15.00 mm**
above the component face of the PCB. The PCB alone does not set the
height. The ordering code remains `ECP.2S.306.CLV`. H15 identifies the
CoHDL assembly. Check the actual stack with a sample before tooling.

## Source drawings

The [source manifest](README.md#lemo-ecp2s306clv) records three
documents, hashes, retrieval dates and the product URL. Originals
remain outside the package under LIBRARY.md section 2. No vendor CAD
was used. On 2026-12-18 we read the drawing and contact table for the
exact code on pp. 2–3. The ECP elbow row on printed p. 82 of
CAT.UM.LEN.P1217 directs the reader to P1 and P24. Printed pp. 158 and
168 are PDF pp. 160 and 170. The US catalogue repeats P24 on printed
p. 157. Use the **2S.306** row. The 1S row calls for a different drill.

## Electrical and PCB view

The insert has six low-voltage contacts and a stepped half-moon key.
Pin 1 is female. Pins 1–3 use the open symbols on the mating view,
4–6 the filled symbols. The 2.1 kV DC figure is a test voltage.
Determine permissible service voltage and creepage for the equipment
separately. The metal shell has no dedicated PCB terminal here.

Use the P24 section arrows looking down onto the PCB with the mating
end to the right. In the component-side view +x points toward the
opening and +y down. The origin is midway between the rows. The contact
numbers in P24 control the board. The circular mating view alone does
not determine the numbering of a rear elbow.

| Local y (mm) | x = −1.27 | x = +1.27 |
|---:|---:|---:|
| −2.40 | 1 | 6 |
| 0 | 2 | 5 |
| +2.40 | 3 | 4 |

Both P24 drawings call for six Ø0.90 holes on 2.54 × 2.40 pitches.
Use finished plated holes. CoHDL chooses Ø1.60 circular copper for
a 0.35 nominal ring. Minimum nominal copper separation is 0.80.
The 1.30 contact diameter on the exact sheet describes the mating end.
The elbow uses a separate tinned wire (catalogue printed p. 190).
Confirm the wire section and plating allowance before fabrication.

## Panel and placement · mm

The exact 2S drawing gives N = 20, A = 20, M = 3.5, E ≤ 11,
M15 × 1 thread, S1 = 13.5 and S3 = 17. Use B = 19.5 from the
specific drawing, also shown on US printed p. 69. The generic ECP
2S row in CAT.UM.LEN.P1217 gives 19.2. The larger exact-part value
controls the nut envelope here. P1 gives Ø15.1 (+0.1/0), with two
flats 13.6 (+0.1/0) apart. Clock the flats parallel to the vertical
axis. The nominal shank has only 0.05 radial clearance at the minimum
opening. Check rotation and offset in the enclosure stack.

The H15 assembly specification fixes the following datums. They define
the installed model checked under `Installed body` and `Installed range`.

- The elbow drawing sets 2 from the nearest tail row to the rear face.
  The front plane is x = 1.27 + 2 + N = 23.27. Reserve space behind
  the far row to x = −1.27 − 1.60/2 = −2.07, the rear copper tangent.
  The resulting length of 25.34 includes our allowance for the holder.
- The largest circular rim is Ø20. Its top is z = 15 + 20/2 = 25 and
  its bottom is z = 5. All six terminal axes end in the model at
  z = 0. The installed envelope is 25.34 × 20 × 25. No per-part
  height limit is inferred. Check the actual holder and nut clearances.
- Use an example panel between x = 16 and 17 with a nut on either
  side. The review fixture ends at x = 4, before the panel. Keep space
  for tools, cable and plug withdrawal separately. These are design
  choices. A different mating height requires a different assembly.
- The side view's 20 minimum is the reach from the mating axis to the
  end of the shortest tail. H15 leaves at least 5 through the PCB plane
  and 3.4 past the opposite face of 1.60 stock before trimming. Check
  holder height, shoulder clearance, insertion and trimming on hardware.

## Limits of the STEP representation

The body shows two nuts, spanner flats, a washer, six bent leads and a
stepped mating face. The thread is a smooth major-diameter envelope.
Nut thicknesses, engagement details, the insert recess, the retainer
and the Ø0.65 wire depiction are illustrative. The wire locates the
axes only. Do not derive drills, hole tolerances or actual protrusion
from it. PCB fit follows P24. Use a gauge or sample to verify the
assembly and mating arrangement.
