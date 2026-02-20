import { put, get, list } from '@vercel/blob';
import type { PutBlobResult } from '@vercel/blob';

// VoiceForge asset types
export type BlobAssetType = 'demo-audio' | 'diagram-svg' | 'architecture-png' | 'metrics-json';

interface BlobUploadOptions {
  type: BlobAssetType;
  filename: string;
  isPrivate?: boolean;
  ttl?: number;
}

// Upload asset to Vercel Blob
export async function uploadVoiceForgeAsset(
  data: Buffer | ReadableStream,
  options: BlobUploadOptions
): Promise<PutBlobResult> {
  const pathname = `voiceforge/${options.type}/${options.filename}`;
  
  const blob = await put(pathname, data, {
    access: options.isPrivate !== false ? 'private' : 'public',
    addRandomSuffix: true,
    contentType: getContentType(options.type),
  });
  
  return blob;
}

// Retrieve private blob with authentication
export async function getPrivateAsset(url: string): Promise<Response> {
  const { stream, blob } = await get(url, {
    access: 'private',
  });
  
  return new Response(stream, {
    headers: {
      'Content-Type': blob.contentType,
      'Content-Length': blob.size.toString(),
      'Cache-Control': 'private, max-age=3600',
    },
  });
}

// List all VoiceForge assets
export async function listVoiceForgeAssets(type?: BlobAssetType): Promise<string[]> {
  const prefix = type ? `voiceforge/${type}/` : 'voiceforge/';
  const { blobs } = await list({ prefix });
  return blobs.map(b => b.url);
}

// Helper: Content type mapping
function getContentType(type: BlobAssetType): string {
  const types: Record<BlobAssetType, string> = {
    'demo-audio': 'audio/mp3',
    'diagram-svg': 'image/svg+xml',
    'architecture-png': 'image/png',
    'metrics-json': 'application/json',
  };
  return types[type];
}
