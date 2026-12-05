// Types for tools/mesh.mjs (a plain Node module), for the tests.
export interface MeshRecord {
  source_sha256: string;
  source_bytes: number;
  tool: string;
  tool_version: number;
  converter: string;
  converter_version: string;
  params: Record<string, string | number>;
  vertices: number;
  triangles: number;
}
export const TOOL: string;
export const TOOL_VERSION: number;
export const CONVERTER: string;
export const CONVERTER_VERSION: string;
export const PARAMS: Readonly<Record<string, string | number>>;
export function sha256Hex(bytes: Uint8Array): string;
export function stepToGlb(step: Uint8Array): Promise<{ glb: Uint8Array; record: MeshRecord }>;
