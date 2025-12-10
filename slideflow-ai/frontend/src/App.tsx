import { useState, useCallback, useEffect, useRef } from 'react';
import { Upload, Loader2, Download, Sparkles } from 'lucide-react';
import { useDropzone } from 'react-dropzone';
import { uploadPresentation, getJobStatus, exportProject, type JobStatusResponse } from './lib/api';
import SlideFlowViewer from './components/SlideFlowViewer';
import { cn } from './lib/utils';

function App() {
  const [jobId, setJobId] = useState<string | null>(null);
  const [jobStatus, setJobStatus] = useState<JobStatusResponse | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Poll for job status
  useEffect(() => {
    if (!jobId) return;

    let isSubscribed = true;
    let timeoutId: any;

    const poll = async () => {
      if (!isSubscribed) return;

      try {
        console.log('Polling job status...');
        const status = await getJobStatus(jobId);
        
        if (!isSubscribed) return;
        
        setJobStatus(status);
        console.log('Job status:', status.status);

        if (status.status === 'completed' || status.status === 'failed') {
          console.log('Job finished:', status.status);
          console.log('ReactFlow output:', status.reactflow_output);
          return; // Stop polling
        }

        // Schedule next poll
        timeoutId = setTimeout(poll, 2000);
      } catch (err) {
        console.error('Error fetching job status:', err);
        // Retry even on error
        if (isSubscribed) {
          timeoutId = setTimeout(poll, 2000);
        }
      }
    };

    // Initial poll
    poll();

    return () => {
      isSubscribed = false;
      if (timeoutId) clearTimeout(timeoutId);
    };
  }, [jobId]);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return;

    const file = acceptedFiles[0];
    setIsUploading(true);
    setError(null);

    try {
      console.log('Uploading file:', file.name, file.size);
      const response = await uploadPresentation(file);
      console.log('Upload response:', response);
      setJobId(response.job_id);
      
      // Start polling for status
      const status = await getJobStatus(response.job_id);
      console.log('Initial job status:', status);
      setJobStatus(status);
    } catch (err: any) {
      console.error('Upload error:', err);
      console.error('Error response:', err.response?.data);
      setError(err.response?.data?.detail || err.message || 'Upload failed');
    } finally {
      setIsUploading(false);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/vnd.ms-powerpoint': ['.ppt'],
      'application/vnd.openxmlformats-officedocument.presentationml.presentation': ['.pptx'],
    },
    maxFiles: 1,
    disabled: isUploading,
  });

  const handleExport = async () => {
    if (!jobId) return;

    try {
      const result = await exportProject(jobId, 'json');
      // Trigger download
      window.open(result.download_url, '_blank');
    } catch (err) {
      console.error('Export error:', err);
    }
  };


  const handleReset = () => {
    setJobId(null);
    setJobStatus(null);
    setError(null);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <header className="border-b border-white/10 bg-black/20 backdrop-blur-xl">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg">
                <Sparkles className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-white">SlideFlow AI</h1>
                <p className="text-sm text-purple-300">PPT to ReactFlow Converter</p>
              </div>
            </div>

            {jobStatus?.status === 'completed' && (
              <div className="flex gap-2">
                <button
                  onClick={handleExport}
                  className="px-4 py-2 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-lg hover:shadow-lg hover:shadow-purple-500/50 transition-all flex items-center gap-2"
                >
                  <Download className="w-4 h-4" />
                  Export JSON
                </button>
                <button
                  onClick={handleReset}
                  className="px-4 py-2 bg-white/10 text-white rounded-lg hover:bg-white/20 transition-all"
                >
                  New Upload
                </button>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 py-8">
        {!jobId ? (
          /* Upload Zone */
          <div className="max-w-2xl mx-auto mt-20">
            <div className="text-center mb-8">
              <h2 className="text-4xl font-bold text-white mb-4">
                Transform Your Presentations
              </h2>
              <p className="text-lg text-purple-200">
                Upload any PowerPoint deck and watch AI convert it into an interactive ReactFlow experience
              </p>
            </div>

            <div
              {...getRootProps()}
              className={cn(
                "border-2 border-dashed rounded-2xl p-12 text-center cursor-pointer transition-all",
                isDragActive
                  ? "border-purple-500 bg-purple-500/10 scale-105"
                  : "border-white/20 bg-white/5 hover:border-purple-400 hover:bg-white/10",
                isUploading && "opacity-50 cursor-not-allowed"
              )}
            >
              <input {...getInputProps()} />
              
              <div className="flex flex-col items-center gap-4">
                {isUploading ? (
                  <>
                    <Loader2 className="w-16 h-16 text-purple-400 animate-spin" />
                    <p className="text-xl text-white">Uploading...</p>
                  </>
                ) : (
                  <>
                    <div className="p-4 bg-gradient-to-br from-blue-500/20 to-purple-600/20 rounded-full">
                      <Upload className="w-12 h-12 text-purple-300" />
                    </div>
                    <div>
                      <p className="text-xl text-white mb-2">
                        {isDragActive ? "Drop your file here" : "Drag & drop your PowerPoint file"}
                      </p>
                      <p className="text-sm text-purple-300">
                        or click to browse • PPT, PPTX • Max 100MB
                      </p>
                    </div>
                  </>
                )}
              </div>
            </div>

            {error && (
              <div className="mt-4 p-4 bg-red-500/10 border border-red-500/50 rounded-lg">
                <p className="text-red-300">{error}</p>
              </div>
            )}

            {/* Features */}
            <div className="grid grid-cols-3 gap-4 mt-12">
              {[
                { title: 'AI Vision', desc: 'Gemini-powered content extraction' },
                { title: 'Smart Layouts', desc: 'Auto-detect slide templates' },
                { title: 'Animations', desc: 'Smooth Framer Motion effects' },
              ].map((feature, i) => (
                <div key={i} className="p-4 bg-white/5 rounded-lg border border-white/10">
                  <h3 className="text-white font-semibold mb-1">{feature.title}</h3>
                  <p className="text-sm text-purple-300">{feature.desc}</p>
                </div>
              ))}
            </div>
          </div>
        ) : (
          /* Processing / Viewer */
          <div>
            {jobStatus?.status === 'processing' && (
              <div className="max-w-2xl mx-auto mt-20">
                <div className="bg-white/5 border border-white/10 rounded-2xl p-8">
                  <div className="flex flex-col items-center gap-4">
                    <Loader2 className="w-16 h-16 text-purple-400 animate-spin" />
                    <div className="text-center">
                      <h3 className="text-2xl font-bold text-white mb-2">
                        Processing Your Presentation
                      </h3>
                      <p className="text-purple-300 mb-4">
                        AI agents are analyzing your slides...
                      </p>
                      <div className="w-full bg-white/10 rounded-full h-2 overflow-hidden">
                        <div
                          className="h-full bg-gradient-to-r from-blue-500 to-purple-600 transition-all duration-500"
                          style={{ width: `${jobStatus.progress * 100}%` }}
                        />
                      </div>
                      <p className="text-sm text-purple-400 mt-2">
                        {Math.round(jobStatus.progress * 100)}% • {jobStatus.slides_processed} / {jobStatus.total_slides} slides
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {jobStatus?.status === 'completed' && jobStatus.reactflow_output && (
              <SlideFlowViewer
                reactflowData={jobStatus.reactflow_output}
                jobId={jobId}
                onReset={handleReset}
              />
            )}

            {jobStatus?.status === 'failed' && (
              <div className="max-w-2xl mx-auto mt-20">
                <div className="bg-red-500/10 border border-red-500/50 rounded-2xl p-8">
                  <h3 className="text-2xl font-bold text-red-300 mb-2">Processing Failed</h3>
                  <p className="text-red-200">{jobStatus.error || 'An unknown error occurred'}</p>
                  <button
                    onClick={handleReset}
                    className="mt-4 px-4 py-2 bg-white/10 text-white rounded-lg hover:bg-white/20 transition-all"
                  >
                    Try Again
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-white/10 bg-black/20 backdrop-blur-xl mt-20">
        <div className="container mx-auto px-6 py-6 text-center text-purple-300 text-sm">
          <p>Powered by Google Gemini AI • Built with React, ReactFlow & Framer Motion</p>
        </div>
      </footer>
    </div>
  );
}

export default App;
