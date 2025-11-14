import type { RetrievalMode } from '../hooks/useRagSession';

const retrievalModes: Array<{ value: RetrievalMode; label: string; helper: string }> = [
  { value: 'hybrid', label: 'Hybrid (vector + graph)', helper: 'Best default for multi-domain reasoning.' },
  { value: 'graph-first', label: 'Graph-first', helper: 'Exact keywords & relationship-heavy queries.' },
  { value: 'vector', label: 'Vector-only', helper: 'Semantic mood/theme searches and fuzzy intent.' }
];

const sampleQuestions: Array<{ label: string; prompt: string; mode: RetrievalMode }> = [
  { label: 'Famous Korean movies', prompt: 'Show me famous Korean movies', mode: 'graph-first' },
  { label: 'Best sci-fi movies', prompt: 'What are the best sci-fi movies in the database?', mode: 'graph-first' },
  { label: 'Questioning reality', prompt: 'Find stories about questioning reality and illusions', mode: 'vector' },
  { label: 'Heartbreaking ballads', prompt: 'What are some heartbreaking emotional ballads?', mode: 'vector' },
  { label: 'Korean content', prompt: 'What Korean content is available?', mode: 'hybrid' },
  { label: 'Cutting-edge EVs', prompt: 'What vehicles use cutting-edge electric technology?', mode: 'hybrid' },
  { label: 'Matrix vs Inception', prompt: 'Compare The Matrix and Inception - what themes do they share?', mode: 'hybrid' },
  { label: 'EV evolution', prompt: 'How has electric vehicle technology evolved?', mode: 'hybrid' },
  { label: 'Nolan vibe music', prompt: 'I love Christopher Nolan movies. What music would match that vibe?', mode: 'hybrid' },
  { label: 'Commute options', prompt: 'What are reliable and efficient transportation options for daily commuting?', mode: 'hybrid' },
  { label: 'Fastest trains', prompt: 'Show me the fastest trains in the world', mode: 'graph-first' },
  { label: 'Fuel-efficient aircraft', prompt: 'What are the most fuel-efficient commercial aircraft?', mode: 'graph-first' },
  { label: 'Famous ocean liners', prompt: 'Find famous ocean liners from history', mode: 'graph-first' },
  { label: 'High speed + performance', prompt: 'What transportation options offer the highest speeds and performance?', mode: 'vector' },
  { label: 'Luxurious travel', prompt: 'What are the most luxurious ways to travel?', mode: 'vector' },
  { label: 'Cutting-edge transport tech', prompt: 'What transportation technologies represent cutting-edge innovation?', mode: 'vector' },
  { label: 'Japanese transportation', prompt: 'What Japanese transportation options are available?', mode: 'hybrid' },
  { label: 'European transportation', prompt: 'What represents the best of European transportation?', mode: 'hybrid' },
  { label: 'Long-distance evolution', prompt: 'How has long-distance transportation evolved over time?', mode: 'hybrid' },
  { label: 'High-speed rail vs air', prompt: 'Compare high-speed rail versus air travel for medium distances', mode: 'hybrid' },
  { label: 'Tech influencing sectors', prompt: 'How has transportation technology influenced other sectors?', mode: 'hybrid' },
  { label: 'Eco-friendly transport', prompt: 'What are the most environmentally friendly transportation options?', mode: 'hybrid' },
  { label: 'Continents & cultures', prompt: 'What connects different continents and cultures?', mode: 'hybrid' },
  { label: 'Military vs civilian', prompt: 'How do military and civilian transportation technologies compare?', mode: 'hybrid' },
  { label: 'World record vehicles', prompt: 'What transportation vehicles hold world records?', mode: 'hybrid' },
  { label: 'Fast things', prompt: 'Show me fast things', mode: 'vector' },
  { label: 'No fossil fuels', prompt: "What transportation options don't use fossil fuels?", mode: 'hybrid' },
  { label: 'Tokyo to Paris', prompt: 'If I needed to travel from Tokyo to Paris, what options would I have?', mode: 'hybrid' },
  {
    label: 'Efficient + luxurious + advanced',
    prompt: 'What are the most efficient, luxurious, and technologically advanced transportation options?',
    mode: 'hybrid'
  },
  { label: 'Transport innovation', prompt: 'Tell me everything about modern transportation innovation', mode: 'hybrid' },
  { label: 'EV influences', prompt: 'What technologies influenced modern electric vehicles?', mode: 'hybrid' },
  { label: 'Culture impact', prompt: 'How have transportation advances shaped culture and society?', mode: 'hybrid' },
  { label: 'Futuristic transportation', prompt: 'What transportation technologies seem most futuristic?', mode: 'vector' },
  {
    label: 'Cost-effective transport',
    prompt: 'What transportation options are most cost-effective for different use cases?',
    mode: 'hybrid'
  },
  { label: 'Safest transportation', prompt: 'What are the safest and most reliable forms of transportation?', mode: 'hybrid' },
  {
    label: 'Urban transportation',
    prompt: 'What transportation options work best in densely populated urban areas?',
    mode: 'hybrid'
  },
  { label: 'World-changing vehicles', prompt: 'What transportation vehicles changed the world?', mode: 'hybrid' },
  {
    label: 'Energy efficiency comparison',
    prompt: 'Compare the energy efficiency of different transportation modes',
    mode: 'hybrid'
  },
  {
    label: 'Specialized transportation tech',
    prompt: 'What are some specialized or unusual transportation technologies?',
    mode: 'vector'
  },
  {
    label: 'Integrated modern systems',
    prompt: 'How do different transportation technologies work together in modern systems?',
    mode: 'hybrid'
  }
];

type PromptPanelProps = {
  prompt: string;
  onPromptChange: (value: string) => void;
  onSubmit: () => void;
  disabled: boolean;
  retrievalMode: RetrievalMode;
  onRetrievalModeChange: (value: RetrievalMode) => void;
};

const PromptPanel = ({
  prompt,
  onPromptChange,
  onSubmit,
  disabled,
  retrievalMode,
  onRetrievalModeChange
}: PromptPanelProps) => (
  <section className="panel">
    <header>
      <h2>Ask the graph</h2>
      <p className="helper-text">Provide a question and choose how retrieval should be routed.</p>
    </header>

    <div className="sample-questions">
      <p className="helper-text">Test prompts</p>
      <div className="sample-pill-group">
        {sampleQuestions.map((sample) => (
          <button
            key={sample.prompt}
            type="button"
            className="sample-pill"
            onClick={() => {
              onPromptChange(sample.prompt);
              onRetrievalModeChange(sample.mode);
            }}
          >
            {sample.label}
          </button>
        ))}
      </div>
    </div>

    <textarea
      className="prompt-input"
      value={prompt}
      placeholder='Try "What makes Inception similar to The Matrix?" or pick another domain query.'
      onChange={(event) => onPromptChange(event.target.value)}
    />

    <div className="control-row">
      <label htmlFor="retrieval-mode" className="helper-text">
        Retrieval mode
      </label>
      <select
        id="retrieval-mode"
        className="retrieval-select"
        value={retrievalMode}
        onChange={(event) => onRetrievalModeChange(event.target.value as RetrievalMode)}
      >
        {retrievalModes.map((mode) => (
          <option key={mode.value} value={mode.value}>
            {mode.label}
          </option>
        ))}
      </select>

      <button className="cta" type="button" onClick={onSubmit} disabled={disabled}>
        {disabled ? 'Thinking…' : 'Generate answer'}
      </button>
    </div>

    <ul className="mode-hints">
      {retrievalModes.map((mode) => (
        <li key={mode.value} data-active={retrievalMode === mode.value}>
          <strong>{mode.label} · </strong>
          <span>{mode.helper}</span>
        </li>
      ))}
    </ul>
  </section>
);

export default PromptPanel;
