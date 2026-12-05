// The slice of occt-import-js's API the viewer's worker uses (the package
// ships no types). See node_modules/occt-import-js/README.md.
declare module "occt-import-js" {
  interface OcctMesh {
    name?: string;
    color?: number[];
    brep_faces?: { first: number; last: number; color: number[] | null }[];
    attributes: {
      position: { array: number[] };
      normal?: { array: number[] };
    };
    index: { array: number[] };
  }
  interface OcctResult {
    success: boolean;
    meshes?: OcctMesh[];
  }
  interface Occt {
    ReadStepFile(
      content: Uint8Array,
      params: { linearUnit?: "millimeter" | "centimeter" | "meter" | "inch" | "foot" } | null,
    ): OcctResult;
  }
  export default function occtimportjs(overrides?: {
    wasmBinary?: ArrayBuffer | ArrayBufferLike;
    locateFile?: (path: string) => string;
  }): Promise<Occt>;
}
