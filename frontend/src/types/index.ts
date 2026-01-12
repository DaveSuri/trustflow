export enum UserRole {
  CLIENT = "client",
  PROVIDER = "provider",
  ARBITRATOR = "arbitrator",
  ADMIN = "admin",
}

export interface User {
  id: number;
  email: string;
  phone: string;
  role: UserRole;
  kyc_status: string;
  full_name?: string;
  created_at: string;
}

export enum DealStatus {
  DRAFT = "draft",
  PENDING_ACCEPTANCE = "pending_acceptance",
  ACCEPTED = "accepted",
  FUNDED = "funded",
  IN_PROGRESS = "in_progress",
  COMPLETED = "completed",
  CANCELLED = "cancelled",
  DISPUTED = "disputed",
}

export interface Deal {
  id: number;
  client_id: number;
  provider_id?: number;
  total_amount: string;
  status: DealStatus;
  terms?: string;
  auto_approval_hours: number;
  created_at: string;
  accepted_at?: string;
  funded_at?: string;
  completed_at?: string;
}

export enum MilestoneStatus {
  PENDING = "pending",
  SUBMITTED = "submitted",
  APPROVED = "approved",
  RELEASED = "released",
  DISPUTED = "disputed",
  REJECTED = "rejected",
}

export interface Milestone {
  id: number;
  deal_id: number;
  amount: string;
  description: string;
  deadline?: string;
  status: MilestoneStatus;
  sequence: number;
  submitted_at?: string;
  approved_at?: string;
  released_at?: string;
  created_at: string;
}

export enum PaymentStatus {
  PENDING = "pending",
  INITIATED = "initiated",
  COMPLETED = "completed",
  FAILED = "failed",
  REFUNDED = "refunded",
}

export interface Payment {
  id: number;
  deal_id: number;
  amount: string;
  upi_transaction_id?: string;
  status: PaymentStatus;
  bank_reference?: string;
  created_at: string;
  completed_at?: string;
}

export enum DisputeReason {
  NON_DELIVERY = "non_delivery",
  PARTIAL_DELIVERY = "partial_delivery",
  QUALITY_MISMATCH = "quality_mismatch",
  DEADLINE_BREACH = "deadline_breach",
  SCOPE_AMBIGUITY = "scope_ambiguity",
  OTHER = "other",
}

export enum DisputeStatus {
  RAISED = "raised",
  EVIDENCE_WINDOW = "evidence_window",
  EVIDENCE_LOCKED = "evidence_locked",
  ARBITRATION = "arbitration",
  RESOLVED = "resolved",
  CANCELLED = "cancelled",
}

export interface Dispute {
  id: number;
  deal_id: number;
  milestone_id?: number;
  raised_by_id: number;
  reason_code: DisputeReason;
  description?: string;
  status: DisputeStatus;
  evidence_window_closes_at?: string;
  evidence_locked_at?: string;
  created_at: string;
  resolved_at?: string;
}

export enum EvidenceType {
  FILE = "file",
  URL = "url",
  CHAT_LOG = "chat_log",
  HASH = "hash",
  TIMESTAMP_PROOF = "timestamp_proof",
}

export interface Evidence {
  id: number;
  dispute_id: number;
  uploaded_by_id: number;
  evidence_type: EvidenceType;
  file_hash?: string;
  url?: string;
  content_hash?: string;
  created_at: string;
}

export enum DecisionType {
  FULL_RELEASE = "full_release",
  PARTIAL_RELEASE = "partial_release",
  FULL_REFUND = "full_refund",
}

export interface Arbitration {
  id: number;
  dispute_id: number;
  arbitrator_id: number;
  decision_type: DecisionType;
  decision_amount?: string;
  reason: string;
  blockchain_tx_hash?: string;
  created_at: string;
  executed_at?: string;
}
