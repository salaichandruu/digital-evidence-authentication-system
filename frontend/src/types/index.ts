export type UserRole = "ADMIN" | "INVESTIGATOR";

export interface InvestigatorProfile {
  badge_number: string;
  department: string;
  designation: string;
  phone: string;
  specialization: string;
}

export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  investigator_profile?: InvestigatorProfile;
  last_login?: string;
  created_at: string;
}

export interface Investigation {
  id: number;
  case_id: string;
  title: string;
  description: string;
  cybercrime_category: string;
  incident_date: string;
  suspect_info: string;
  victim_info: string;
  status: string;
  lead_investigator: number;
  lead_investigator_name: string;
  created_by: number;
  created_by_name: string;
  evidence_count: number;
  created_at: string;
  updated_at: string;
}

export interface EvidenceHash {
  algorithm: string;
  original_hash: string;
  latest_verified_hash: string;
  verification_status: string;
  last_verified_at: string | null;
  verified_by_name: string;
}

export interface EncryptionRecord {
  algorithm: string;
  key_version: string;
  encrypted_at: string;
  last_decrypted_at: string | null;
  last_decrypted_by_name: string;
  decryption_count: number;
}

export interface EvidenceFile {
  id: number;
  evidence_id: string;
  investigation: number;
  case_id: string;
  case_title: string;
  uploaded_by: number;
  uploaded_by_name: string;
  original_filename: string;
  file_extension: string;
  file_category: "IMAGE" | "VIDEO" | "AUDIO" | "DOCUMENT" | "DATA";
  mime_type: string;
  file_size: number;
  is_encrypted: boolean;
  integrity_status: "PENDING" | "INTEGRITY_VERIFIED" | "INTEGRITY_MISMATCH";
  description: string;
  hash_record?: EvidenceHash;
  encryption_record?: EncryptionRecord;
  uploaded_at: string;
}

export interface ELAResult {
  id: number;
  evidence: number;
  ela_image_path: string;
  ela_image_url: string;
  quality_level: number;
  mean_error: number;
  max_error: number;
  std_error: number;
  high_variance_regions: Array<{
    region: string;
    x: number;
    y: number;
    width: number;
    height: number;
    mean_error: number;
  }>;
  observations: string;
  created_at: string;
}

export interface CNNPrediction {
  id: number;
  evidence: number;
  evidence_code?: string;
  original_filename?: string;
  case_id?: string;
  investigation_id?: number;
  model_status: "TRAINED" | "MODEL_NOT_TRAINED";
  model_version: string;
  prediction_label: string;
  confidence_score: number | null;
  raw_score: number | null;
  disclaimer: string;
  created_at: string;
}

export interface PHashResult {
  id: number;
  evidence: number;
  evidence_code?: string;
  compared_evidence: number | null;
  compared_evidence_code?: string;
  phash_value: string;
  compared_phash_value: string;
  hamming_distance: number | null;
  similarity_percentage: number | null;
  is_visually_similar: boolean;
  observations: string;
  created_at: string;
}

export interface ImageAnalysis {
  id: number;
  evidence: number;
  evidence_code: string;
  original_filename: string;
  status: string;
  summary: string;
  ela_result?: ELAResult;
  cnn_prediction?: CNNPrediction;
  phash_result?: PHashResult;
  created_at: string;
}

export interface ExtractedFrame {
  id: number;
  frame_number: number;
  timestamp_seconds: number;
  frame_image_url: string;
  thumbnail_url: string;
  ela_image_url: string;
  mean_ela_error: number | null;
  cnn_label: string;
  cnn_confidence: number | null;
}

export interface VideoAnalysis {
  id: number;
  evidence: number;
  evidence_code: string;
  original_filename: string;
  duration_seconds: number;
  fps: number;
  frame_count: number;
  width: number;
  height: number;
  codec: string;
  extracted_frame_count: number;
  summary: string;
  frames: ExtractedFrame[];
  created_at: string;
}

export interface AnomalyResult {
  id: number;
  algorithm: string;
  is_anomaly: boolean;
  anomaly_score: number;
  normal_observations: string[];
  unusual_observations: string[];
  explanation: string;
}

export interface MetadataAnalysis {
  id: number;
  evidence: number;
  evidence_code: string;
  original_filename: string;
  extracted_metadata: Record<string, unknown>;
  exif_data: Record<string, unknown>;
  file_properties: Record<string, unknown>;
  anomaly_result?: AnomalyResult;
  created_at: string;
}

export interface EvidenceComparison {
  id: number;
  evidence_a: number;
  evidence_b: number;
  evidence_a_code: string;
  evidence_b_code: string;
  evidence_a_name: string;
  evidence_b_name: string;
  sha256_match: boolean;
  phash_similarity: number | null;
  ela_diff_score: number | null;
  metadata_differences: Record<string, { evidence_a: unknown; evidence_b: unknown }>;
  video_frame_comparison: Record<string, unknown>;
  comparison_summary: string;
  created_at: string;
}

export interface ChainOfCustodyRecord {
  id: number;
  evidence: number;
  evidence_code: string;
  evidence_filename: string;
  investigation: number;
  case_id: string;
  actor: number;
  actor_name: string;
  actor_role: string;
  action: string;
  details: string;
  ip_address: string | null;
  previous_record_hash: string;
  record_hash: string;
  timestamp: string;
}

export interface ForensicReport {
  id: number;
  report_id: string;
  investigation: number;
  case_id: string;
  case_title: string;
  evidence: number | null;
  evidence_code: string;
  generated_by: number;
  generated_by_name: string;
  title: string;
  investigator_conclusions: string;
  automated_findings_summary: Record<string, unknown>;
  pdf_file_path: string;
  generated_at: string;
}

export interface NotificationItem {
  id: number;
  title: string;
  message: string;
  severity: "INFO" | "WARNING" | "CRITICAL";
  is_read: boolean;
  evidence_code: string;
  case_id: string;
  created_at: string;
}
