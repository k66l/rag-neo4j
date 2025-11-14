import { describe, expect, it, vi } from 'vitest';
import { renderToString } from 'react-dom/server';
import App from '../App';

vi.mock('../hooks/useRagSession', () => {
  const noop = vi.fn();
  return {
    default: () => ({
      prompt: 'demo prompt',
      setPrompt: noop,
      lastQuestion: 'demo prompt',
      answer: null,
      isLoading: false,
      error: null,
      runQuery: noop
    })
  };
});

describe('App', () => {
  it('renders the hero prompt panel', () => {
    const markup = renderToString(<App />);
    expect(markup).toContain('Ask the graph');
  });
});
