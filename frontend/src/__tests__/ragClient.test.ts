import { describe, expect, it, vi, beforeEach, afterEach } from 'vitest';
import { submitRagQuery, fetchContextSeeds } from '../services/ragClient';

const mockFetch = vi.fn();
const originalFetch = globalThis.fetch;

beforeEach(() => {
  mockFetch.mockReset();
  globalThis.fetch = mockFetch as unknown as typeof fetch;
});

afterEach(() => {
  mockFetch.mockReset();
  globalThis.fetch = originalFetch;
});

describe('ragClient', () => {
  it('parses rag/query payloads', async () => {
    mockFetch.mockResolvedValue({
      ok: true,
      json: async () => ({ answer: 'ok', reasoning: [], citations: [] })
    });

    const result = await submitRagQuery({ prompt: 'hi' });
    expect(result.answer).toBe('ok');
    expect(mockFetch).toHaveBeenCalledWith(expect.stringContaining('/rag/query'), expect.any(Object));
  });

  it('throws when rag/query fails', async () => {
    mockFetch.mockResolvedValue({ ok: false, status: 500 });
    await expect(submitRagQuery({ prompt: 'fail' })).rejects.toThrow();
  });

  it('fetches context seeds', async () => {
    mockFetch.mockResolvedValue({
      ok: true,
      json: async () => [{ id: '1', title: 'node', summary: 'demo', score: 0.9 }]
    });

    const seeds = await fetchContextSeeds('demo');
    expect(seeds).toHaveLength(1);
    expect(mockFetch).toHaveBeenCalledWith(expect.stringContaining('/graph/context?topic=demo'));
  });
});
