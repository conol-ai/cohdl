import { Euler, Matrix4, Vector3 } from "three";
import { describe, expect, it } from "vitest";
import type { FootprintDoc, PadDoc } from "../src/ui/api";
import { landGeometry, modelPlacement, placeModelPoint, placePoint } from "../src/ui/land3d";

const close = (a: number[], b: number[]) => a.forEach((v, i) => expect(v).toBeCloseTo(b[i], 9));

describe("land frame → model frame", () => {
  it("negates y: a pad below the origin in the footprint is below it on screen", () => {
    close(placePoint([0, 0], 1, 2, 0), [1, -2]);
  });

  it("turns a pad the way the SVG preview does (counter-clockwise as seen)", () => {
    // +x edge of a pad at the origin, rotated 90: it now points up the screen (+y in the model frame).
    close(placePoint([0.5, 0], 0, 0, 90), [0, 0.5]);
  });

  it("draws pads and courtyard, and names pads whose definition is absent", () => {
    const fp: FootprintDoc = {
      placeholder: false,
      pads: [
        { number: "1", pad: "p::A", x: "-1", y: "0.5" },
        { number: "2", pad: "p::GONE", x: "1", y: "0" },
      ],
      courtyard: { shape: "rect", at: ["0", "1"], size: ["4", "2"] },
    } as FootprintDoc;
    const pads = new Map<string, PadDoc>([["p::A", { shape: "rect", size: ["1", "0.5"] }]]);
    const g = landGeometry(fp, pads);
    expect(g.missing).toEqual(["2"]);
    const xs = g.pads[0].outline.map((p) => p[0]);
    const ys = g.pads[0].outline.map((p) => p[1]);
    close([Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)], [-1.5, -0.5, -0.75, -0.25]);
    const cy = g.courtyard!.map((p) => p[1]);
    close([Math.min(...cy), Math.max(...cy)], [-2, 0]);
  });
});

describe("model placement", () => {
  it("rotate (0, 0, 270) turns the body as KiCad's Rz(-270) = Rz(+90) does", () => {
    // The SOIC-8 clause: a body long in x becomes long in y.
    close(placeModelPoint({ at: [0, 0, 0], rotate: [0, 0, 270] }, [2, 0, 0]), [0, 2, 0]);
  });

  it("offsets in the footprint frame: at's y is negated, z is height", () => {
    close(placeModelPoint({ at: [0.5, 1, 0.1], rotate: [0, 0, 0] }, [0, 0, 0]), [0.5, -1, 0.1]);
  });

  it("applies X, then Y, then Z — and three.js' ZYX Euler agrees", () => {
    const t = { at: [1, 2, 3] as [number, number, number], rotate: [30, 45, 60] as [number, number, number] };
    const p: [number, number, number] = [0.3, -0.7, 1.1];
    const { position, euler, order } = modelPlacement(t);
    const m = new Matrix4().makeRotationFromEuler(new Euler(...euler, order));
    m.setPosition(...position);
    const v = new Vector3(...p).applyMatrix4(m);
    close([v.x, v.y, v.z], placeModelPoint(t, p));
    // X first: (1,0,0) is fixed by Rx(-90), then Rz(-90) sends it to (0,-1,0).
    // Z first would give (0,0,1) — this point tells the two orders apart.
    close(placeModelPoint({ at: [0, 0, 0], rotate: [90, 0, 90] }, [1, 0, 0]), [0, -1, 0]);
  });
});
