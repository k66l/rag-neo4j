import type { RagResponse } from '../types';

type ResultPanelProps = {
  question: string;
  response?: RagResponse | null;
  loading: boolean;
  error?: string | null;
  onOpenModal: (modal: 'diagram' | 'reasoning' | 'citations' | 'prompt') => void;
};

const ResultPanel = ({ question, response, loading, error, onOpenModal }: ResultPanelProps) => (
  <div className="main-panel-stack">
    <section className="answer-card">
      <header className="answer-header">
        <h3>Answer</h3>
        <p className="helper-text">
          <strong>Question:</strong> {question || 'Waiting for a prompt.'}
        </p>
      </header>
      {loading && <p className="helper-text">Generating graph-grounded response…</p>}
      {error && (
        <p className="helper-text" style={{ color: '#c1121f' }}>
          {error}
        </p>
      )}
      <div className="answer-output">
        <p>{response?.answer ?? 'Your answer will appear here once the call completes.'}</p>
      </div>
      {(response?.retrievalTimeMs || response?.llmTimeMs) && (
        <div className="answer-metrics">
          {response?.retrievalTimeMs && (
            <div className="metric-chip">
              <span>Retrieval</span>
              <strong>{response.retrievalTimeMs.toFixed(0)} ms</strong>
            </div>
          )}
          {response?.llmTimeMs && (
            <div className="metric-chip">
              <span>LLM</span>
              <strong>{response.llmTimeMs.toFixed(0)} ms</strong>
            </div>
          )}
        </div>
      )}

      <div className="modal-trigger-row">
        <button type="button" onClick={() => onOpenModal('diagram')} disabled={!response?.flowDiagram}>
          View retrieval diagram
        </button>
        <button type="button" onClick={() => onOpenModal('reasoning')} disabled={!response?.reasoning?.length}>
          View reasoning path
        </button>
        <button type="button" onClick={() => onOpenModal('citations')} disabled={!response?.citations?.length}>
          View citations
        </button>
        <button type="button" onClick={() => onOpenModal('prompt')} disabled={!response?.llmPrompt}>
          View LLM prompt
        </button>
      </div>
    </section>
  </div>
);

export default ResultPanel;
