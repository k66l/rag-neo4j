import { useMemo, useState } from 'react';
import Layout from './components/Layout';
import PromptPanel from './components/PromptPanel';
import ResultPanel from './components/ResultPanel';
import Modal from './components/Modal';
import MermaidDiagram from './components/MermaidDiagram';
import useRagSession, { type RetrievalMode } from './hooks/useRagSession';

const App = () => {
  const session = useRagSession();
  const [retrievalMode, setRetrievalMode] = useState<RetrievalMode>('hybrid');
  const [activeModal, setActiveModal] = useState<null | 'diagram' | 'reasoning' | 'citations' | 'prompt'>(null);

  const modalContent = useMemo(() => {
    if (!activeModal) {
      return null;
    }

    if (activeModal === 'diagram') {
      return (
        <div>
          <p className="helper-text">Mermaid diagram rendered from backend metadata.</p>
          {session.answer?.flowDiagram ? (
            <MermaidDiagram diagram={session.answer.flowDiagram} />
          ) : (
            <p>No diagram available.</p>
          )}
        </div>
      );
    }

    if (activeModal === 'reasoning') {
      return (
        <div>
          <h4>Reasoning steps</h4>
          {(session.answer?.reasoning?.length ?? 0) > 0 ? (
            <ol className="reasoning-list">
              {session.answer?.reasoning.map((step, index) => (
                <li key={index} className="reasoning-step" style={{ animationDelay: `${index * 0.12}s` }}>
                  {step}
                </li>
              ))}
            </ol>
          ) : (
            <p>No reasoning recorded yet.</p>
          )}
        </div>
      );
    }

    if (activeModal === 'citations') {
      return (
        <div>
          <h4>Citations</h4>
          {(session.answer?.citations?.length ?? 0) > 0 ? (
            <ul className="citation-list">
              {session.answer?.citations.map((citation) => (
                <li key={citation.id} className="citation-item">
                  <strong>{citation.title}</strong>
                  <p className="helper-text">{citation.summary}</p>
                  <p className="helper-text">Score: {(citation.score * 100).toFixed(0)}%</p>
                  {citation.sourceUrl && (
                    <a href={citation.sourceUrl} target="_blank" rel="noreferrer">
                      View source ↗
                    </a>
                  )}
                </li>
              ))}
            </ul>
          ) : (
            <p>No citations yet.</p>
          )}
        </div>
      );
    }

    if (activeModal === 'prompt') {
      const promptText = session.answer?.llmPrompt;
      if (!promptText) {
        return <p>No prompt recorded.</p>;
      }
      const lines = promptText
        .split('\n')
        .map((line) => line.trim())
        .filter(Boolean);
      const questionLine = lines.find((line) => /^question:/i.test(line));
      const contextItems = lines.filter((line) => line.startsWith('-'));

      return (
        <div className="llm-prompt-block">
          {questionLine && (
            <p>
              <strong>Question:</strong> {questionLine.replace(/^question:\s*/i, '')}
            </p>
          )}
          {contextItems.length > 0 && (
            <div>
              <p>
                <strong>Context:</strong>
              </p>
              <ul>
                {contextItems.map((item, index) => (
                  <li key={index}>{item.replace(/^-+\s*/, '')}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      );
    }

    return null;
  }, [activeModal, session.answer]);

  return (
    <Layout>
      <div className="main-panel-stack">
        <PromptPanel
          prompt={session.prompt}
          onPromptChange={session.setPrompt}
          onSubmit={() => session.runQuery(retrievalMode)}
          disabled={session.isLoading}
          retrievalMode={retrievalMode}
          onRetrievalModeChange={setRetrievalMode}
        />

        <ResultPanel
          question={session.lastQuestion}
          response={session.answer}
          loading={session.isLoading}
          error={session.error}
          onOpenModal={(modal) => setActiveModal(modal)}
        />
      </div>
      <Modal
        open={activeModal !== null}
        title={
          activeModal === 'diagram'
            ? 'Retrieval diagram'
            : activeModal === 'reasoning'
            ? 'Reasoning path'
            : activeModal === 'citations'
            ? 'Citations'
            : activeModal === 'prompt'
            ? 'Prompt sent to LLM'
            : ''
        }
        onClose={() => setActiveModal(null)}
      >
        {modalContent}
      </Modal>
    </Layout>
  );
};

export default App;
