import { useCallback, useState, useEffect } from 'react';
import ReactFlow, {
  Node,
  Edge,
  Controls,
  Background,
  MiniMap,
  useNodesState,
  useEdgesState,
  BackgroundVariant,
  Panel,
} from 'reactflow';
import 'reactflow/dist/style.css';
import SlideNode from './SlideNode';
import { ZoomIn, ZoomOut, Maximize2 } from 'lucide-react';

const API_BASE_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';

interface SlideFlowViewerProps {
  reactflowData: {
    nodes: Node[];
    edges: Edge[];
    metadata?: any;
  };
  jobId: string;
  onReset: () => void;
}

const nodeTypes = {
  slideNode: SlideNode,
};

export default function SlideFlowViewer({ reactflowData, jobId, onReset }: SlideFlowViewerProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState(reactflowData.nodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(reactflowData.edges);
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);
  const [rfInstance, setRfInstance] = useState<any>(null);

  // Convert relative URLs to absolute URLs
  const getAbsoluteUrl = (url?: string) => {
    if (!url) return undefined;
    if (url.startsWith('http')) return url;
    return `${API_BASE_URL}${url}`;
  };

  // Keyboard Navigation Effect
  useEffect(() => {
    if (!rfInstance || nodes.length === 0) return;

    const handleKeyDown = (event: KeyboardEvent) => {
      // Find current centered node or use selected
      // We assume nodes are sorted by index effectively
      
      let currentIndex = -1;
      if (selectedNode) {
        currentIndex = nodes.findIndex(n => n.id === selectedNode.id);
      } else {
        // If nothing selected, maybe we are at the beginning?
        currentIndex = 0;
      }

      let nextIndex = currentIndex;

      if (event.key === 'ArrowRight') {
        nextIndex = Math.min(nodes.length - 1, currentIndex + 1);
      } else if (event.key === 'ArrowLeft') {
        nextIndex = Math.max(0, currentIndex - 1);
      } else {
        return;
      }

      if (nextIndex !== -1 && (nextIndex !== currentIndex || !selectedNode)) {
        const targetNode = nodes[nextIndex];
        // Select the node
        setSelectedNode(targetNode);
        
        // Zoom/Pan to the node to make it "occupy screen"
        rfInstance.fitView({
          nodes: [{ id: targetNode.id }],
          padding: 0.1, // Leave some breathing room
          duration: 800, // Smooth 800ms transition
        });
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [rfInstance, nodes, selectedNode]);

  const onNodeClick = useCallback((_event: React.MouseEvent, node: Node) => {
    setSelectedNode(node);
    // Also zoom on click
    if (rfInstance) {
        rfInstance.fitView({
            nodes: [{ id: node.id }],
            padding: 0.2,
            duration: 500
        });
    }
  }, [rfInstance]);

  return (
    <div className="fixed inset-0 z-50 bg-slate-50">
       {/* Instruction Overlay */}
       <div className="absolute bottom-6 left-1/2 -translate-x-1/2 z-10 bg-black/50 backdrop-blur text-white px-4 py-2 rounded-full text-sm opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none border border-white/10">
         Use ⬅️ ➡️ arrow keys to navigate slides
       </div>

      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onNodeClick={onNodeClick}
        onInit={setRfInstance}
        nodeTypes={nodeTypes}
        fitView
        attributionPosition="bottom-left"
        className="bg-slate-50"
      >
        <Background
          variant={BackgroundVariant.Dots}
          gap={20}
          size={1}
          color="#cbd5e1"
          className="opacity-50"
        />
        
        <Controls
          className="bg-white shadow-lg border border-slate-200 rounded-lg overflow-hidden text-slate-700"
          showInteractive={false}
        />
        
        <MiniMap
          className="bg-white shadow-lg border border-slate-200 rounded-lg"
          maskColor="rgba(241, 245, 249, 0.6)"
          nodeColor={(node) => {
            return '#3b82f6';
          }}
        />

        <Panel position="top-left" className="bg-white/80 backdrop-blur shadow-sm border border-slate-200 rounded-lg px-4 py-2">
          <div className="text-slate-900">
            <p className="text-sm font-semibold">
              {reactflowData.metadata?.total_slides || nodes.length} Slides
            </p>
            <p className="text-xs text-slate-500">
              {reactflowData.metadata?.theme_id || 'Interactive Flow'}
            </p>
          </div>
        </Panel>

        <Panel position="top-right" className="flex gap-2">
            <button 
                onClick={onReset}
                className="bg-white/80 backdrop-blur shadow-sm border border-slate-200 px-4 py-2 rounded-lg text-sm font-medium text-slate-700 hover:bg-slate-100 hover:text-slate-900 transition-colors"
            >
                Exit Presentation
            </button>
        </Panel>

        {selectedNode && (
          <Panel position="top-right" className="max-w-md">
            <div className="bg-white/10 backdrop-blur-xl border border-white/20 rounded-lg p-4">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h3 className="text-white font-semibold">
                    Slide {selectedNode.data.index + 1}
                  </h3>
                  <p className="text-xs text-purple-300">
                    {selectedNode.data.template_id || 'default'}
                  </p>
                </div>
                <button
                  onClick={() => setSelectedNode(null)}
                  className="text-white/60 hover:text-white"
                >
                  ✕
                </button>
              </div>
              
              {(selectedNode.data.thumbnail_url || selectedNode.data.image_url) && (
                <img
                  src={getAbsoluteUrl(selectedNode.data.thumbnail_url || selectedNode.data.image_url)}
                  alt={`Slide ${selectedNode.data.index + 1}`}
                  className="w-full rounded-lg mb-3"
                  onError={(e) => {
                    console.error('Detail panel image load error:', selectedNode.data);
                    e.currentTarget.style.display = 'none';
                  }}
                />
              )}

              {selectedNode.data.markdown && (
                <div className="text-sm text-white/80 max-h-40 overflow-y-auto">
                  <pre className="whitespace-pre-wrap font-sans">
                    {selectedNode.data.markdown.substring(0, 200)}
                    {selectedNode.data.markdown.length > 200 && '...'}
                  </pre>
                </div>
              )}
            </div>
          </Panel>
        )}
      </ReactFlow>
    </div>
  );
}
