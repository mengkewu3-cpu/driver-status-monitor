// User authentication
export interface User {
  username: string;
  token?: string;
}

// Detection types
export interface DetectionResult {
  class: string;
  confidence: number;
  bbox: [number, number, number, number]; // x1, y1, x2, y2
}

export interface VideoFrame {
  timestamp: number;
  detections: DetectionResult[];
  imageData?: string;
}

// Violation record
export interface ViolationRecord {
  id: number;
  timestamp: string;
  action: string;
  imagePath: string;
}

// Model settings
export interface ModelSettings {
  confidence: number;
  iou: number;
}

// API Response types
export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
}
