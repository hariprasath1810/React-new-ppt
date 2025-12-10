import { memo } from 'react';
import { Handle, Position, NodeProps } from 'reactflow';
import { motion } from 'framer-motion';
import { FileText, Image as ImageIcon } from 'lucide-react';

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

  const getTemplateIcon = () => {
    switch (data.type) {
      case 'image-heavy':
      case 'full-image':
        return <ImageIcon className="w-4 h-4" />;
      default:
        return <FileText className="w-4 h-4" />;
    }
  };

  const getTemplateColor = () => {
    switch (data.type) {
      case 'title':
        return 'from-blue-500 to-cyan-500';
      case 'section':
        return 'from-purple-500 to-pink-500';
      case 'image-heavy':
      case 'full-image':
        return 'from-green-500 to-emerald-500';
      case 'chart':
        return 'from-orange-500 to-red-500';
      default:
        return 'from-indigo-500 to-purple-500';
    }
  };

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
          w-[800px] bg-white rounded-2xl transition-all duration-300
          ${selected 
            ? 'shadow-[0_0_0_4px_rgba(59,130,246,0.3),0_20px_25px_-5px_rgba(0,0,0,0.1)] border-blue-500' 
            : 'shadow-xl hover:shadow-2xl border border-slate-100'
          }
        `}
      >
        {/* Title Section */}
        <div className="pt-8 px-8 pb-4 text-center">
            <h2 className="text-3xl font-bold text-slate-900 mb-2">
                {data.markdown ? data.markdown.split('\n')[0].replace(/^#+\s*/, '') : `Slide ${data.index + 1}`}
            </h2>
            <p className="text-slate-500 text-sm font-medium uppercase tracking-wider">
                {data.type?.replace('-', ' ') || 'Presentation Slide'}
            </p>
        </div>

        {/* Separator / Progress (Visual decorative) */}
        <div className="flex justify-center mb-8 gap-2">
            <div className="h-1 w-16 bg-gradient-to-r from-blue-500 to-purple-500 rounded-full" />
            <div className="h-1 w-4 bg-slate-200 rounded-full" />
            <div className="h-1 w-4 bg-slate-200 rounded-full" />
        </div>

        {/* Image / Content Area */}
        <div className="px-12 pb-12">
          {imageUrl ? (
            <div className="relative rounded-xl overflow-hidden shadow-sm border border-slate-100 bg-slate-50 aspect-video group">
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
             <div className="aspect-video bg-slate-50 rounded-xl border border-slate-100 flex flex-col items-center justify-center gap-4">
               <FileText className="w-16 h-16 text-slate-300" />
               <p className="text-slate-400 font-medium">No Preview Available</p>
             </div>
          )}
        </div>

        {/* Footer info */}
        <div className="bg-slate-50/50 px-8 py-4 border-t border-slate-100 flex items-center justify-between text-xs text-slate-400 rounded-b-2xl">
           <div className="flex items-center gap-2">
                <span className="font-mono bg-slate-100 px-2 py-1 rounded text-slate-500">
                    ID: {data.slide_id}
                </span>
           </div>
           
            {data.theme && (
              <div className="flex items-center gap-2">
                <span>Theme:</span>
                <div
                    className="w-3 h-3 rounded-full shadow-sm"
                    style={{ backgroundColor: data.theme.primary_color || '#3b82f6' }}
                />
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
