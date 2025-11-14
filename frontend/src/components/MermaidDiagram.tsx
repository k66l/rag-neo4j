import { useEffect, useRef } from 'react';
import mermaid from 'mermaid';

type MermaidDiagramProps = {
  diagram?: string;
  emptyLabel?: string;
};

mermaid.initialize({ startOnLoad: false, theme: 'neutral' });

const normalizeDiagram = (input?: string) => {
  if (!input) {
    return input;
  }

  // Insert new lines when a node declaration follows another statement without whitespace.
  return input.replace(/([)\]}])\s+([A-Za-z0-9_])/g, '$1\n  $2');
};

const MermaidDiagram = ({ diagram, emptyLabel = 'Diagram unavailable' }: MermaidDiagramProps) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  // useRef with a safe alphanumeric id because React's useId can include colons
  // which may produce an invalid id for mermaid and cause render failures.
  const instanceIdRef = useRef(`mermaid-${Math.random().toString(36).slice(2)}`);

  useEffect(() => {
    let isCancelled = false;

    const renderDiagram = async () => {
      if (!diagram || !containerRef.current) {
        if (containerRef.current) {
          containerRef.current.textContent = emptyLabel;
        }
        return;
      }
      const sanitized = normalizeDiagram(diagram);

      try {
        const { svg, bindFunctions } = await mermaid.render(instanceIdRef.current, sanitized ?? '');
        if (!isCancelled && containerRef.current) {
          containerRef.current.innerHTML = svg;
          bindFunctions?.(containerRef.current);
        }
      } catch (error) {
        console.warn('[validation] mermaid render failed', error);
        if (containerRef.current) {
          containerRef.current.textContent = diagram;
        }
      }
    };

    renderDiagram();

    return () => {
      isCancelled = true;
      if (containerRef.current) {
        containerRef.current.innerHTML = '';
      }
    };
  }, [diagram, emptyLabel]);

  console.info('[validation] rendering mermaid diagram', { diagram });

  return <div className="diagram-container" ref={containerRef} role="img" aria-label="Retrieval flow diagram" />;
};

export default MermaidDiagram;
