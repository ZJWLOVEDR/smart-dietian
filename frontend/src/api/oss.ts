interface PresignResponse {
  uploadUrl: string
  accessUrl: string
  contentType: string
}

const API_BASE = '/api/v1'

export async function getPresignUrl(filename: string, size: number): Promise<PresignResponse> {
  const query = new URLSearchParams({ filename, size: String(size) })
  const res = await fetch(`${API_BASE}/oss/presign?${query}`)
  if (!res.ok) throw new Error(`HTTP ${res.status}`)
  return res.json()
}

export async function uploadToOss(
  uploadUrl: string,
  file: File,
  contentType: string
): Promise<void> {
  const res = await fetch(uploadUrl, {
    method: 'PUT',
    body: file,
    headers: { 'Content-Type': contentType },
  })
  if (!res.ok) throw new Error(`Upload failed: HTTP ${res.status}`)
}
