import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Types
export interface SlideImage {
  id: string;
  index: number;
  image_url: string;
  thumbnail_url?: string;
  width: number;
  height: number;
}

export interface UploadResponse {
  job_id: string;
  filename: string;
  slide_count: number;
  slides: SlideImage[];
  message: string;
}

export interface JobStatusResponse {
  job_id: string;
  status: string;
  progress: number;
  slides_processed: number;
  total_slides: number;
  reactflow_output?: any;
  error?: string;
}

export interface EditRequest {
  job_id: string;
  slide_id: string;
  instruction: string;
}

export interface EditResponse {
  success: boolean;
  slide_id: string;
  updated_data: any;
  message: string;
}

// API functions
export const uploadPresentation = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await api.post<UploadResponse>('/api/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
};

export const getJobStatus = async (jobId: string): Promise<JobStatusResponse> => {
  const response = await api.get<JobStatusResponse>(`/api/jobs/${jobId}`);
  return response.data;
};

export const editSlide = async (request: EditRequest): Promise<EditResponse> => {
  const response = await api.post<EditResponse>('/api/edit', request);
  return response.data;
};

export const exportProject = async (jobId: string, format: 'json' | 'react-app' = 'json') => {
  const response = await api.post('/api/export', {
    job_id: jobId,
    format,
    include_assets: true,
  });
  return response.data;
};

export const getSlideImageUrl = (jobId: string, slideIndex: number): string => {
  return `${API_BASE_URL}/api/jobs/${jobId}/slides/${slideIndex}/image`;
};

export const getSlideThumbnailUrl = (jobId: string, slideIndex: number): string => {
  return `${API_BASE_URL}/api/jobs/${jobId}/slides/${slideIndex}/thumbnail`;
};
