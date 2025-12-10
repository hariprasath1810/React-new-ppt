import { memo } from 'react';
import { Handle, Position, NodeProps } from 'reactflow';
import { motion } from 'framer-motion';
import { FileText } from 'lucide-react';

const API_BASE_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';

interface SlideNodeData {
  slide_id: string;
  index: number;
  template_id?: string;
  markdown?: string;
  image_url?: string;
  thumbnail_url?: string;
  theme?: any;
  type?: string;
}

function SlideNode({ data, selected }: NodeProps<SlideNodeData>) {
  // Convert relative URLs to absolute URLs
  const getAbsoluteUrl = (url?: string) => {
    if (!url) return undefined;
    if (url.startsWith('http')) return url;
    return `${API_BASE_URL}${url}`;
  };

  const imageUrl = getAbsoluteUrl(data.thumbnail_url || data.image_url);
  
  // Debug logging
  console.log(`Slide ${data.index} - Raw image_url:`, data.image_url);
  console.log(`Slide ${data.index} - Raw thumbnail_url:`, data.thumbnail_url);
  console.log(`Slide ${data.index} - Final imageUrl:`, imageUrl);

  // Debug logging
  console.log(`Slide ${data.index} - Raw image_url:`, data.image_url);
  console.log(`Slide ${data.index} - Raw thumbnail_url:`, data.thumbnail_url);
  console.log(`Slide ${data.index} - Final imageUrl:`, imageUrl);


  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.8 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.3 }}
      whileHover={{ scale: 1.02 }}
      className="relative"
    >
      <Handle
        type="target"
        position={Position.Left}
        className="w-4 h-4 !bg-blue-500 border-4 border-white shadow-sm"
      />

      <div
        className={`
          w-[1200px] bg-white rounded-xl transition-all duration-300
          ${selected 
            ? 'shadow-[0_0_0_4px_rgba(59,130,246,0.3),0_20px_25px_-5px_rgba(0,0,0,0.1)] border-blue-500' 
            : 'shadow-2xl hover:shadow-[0_25px_50px_-12px_rgba(0,0,0,0.25)] border border-slate-100'
          }
        `}
      >
        {/* Image / Content Area Only */}
        <div className="p-0">
          {imageUrl ? (
            <div className="relative overflow-hidden bg-slate-50 aspect-video group rounded-xl">
              <img
                src={imageUrl}
                alt={`Slide ${data.index + 1}`}
                className="w-full h-full object-contain"
                loading="lazy"
                onError={(e) => {
                  e.currentTarget.style.display = 'none';
                }}
              />
            </div>
          ) : (
             <div className="aspect-video bg-slate-50 rounded-xl flex flex-col items-center justify-center gap-4">
               <FileText className="w-24 h-24 text-slate-200" />
               <p className="text-slate-300 font-medium text-xl">Processing Slide...</p>
             </div>
          )}
        </div>
      </div>

      <Handle
        type="source"
        position={Position.Right}
        className="w-4 h-4 !bg-blue-500 border-4 border-white shadow-sm"
      />
    </motion.div>
  );
}

export default memo(SlideNode);
