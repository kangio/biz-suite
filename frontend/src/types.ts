export interface BusinessDocument {
  id: number;
  document_no: string;
  document_type: string;
  document_type_label: string;
  document_date: string;
  customer?: number | null;
  supplier?: number | null;
  partner_code: string;
  partner_name: string;
  contact_name: string;
  phone: string;
  address: string;
  shipping_method: string;
  delivery_person: string;
  handler: string;
  total_amount: string;
  status: string;
  status_label: string;
  remark: string;
  lines?: BusinessDocumentLine[];
}

export interface BusinessDocumentLine {
  id?: number;
  line_no: number;
  warehouse: string;
  business_type: string;
  item?: number | null;
  item_code: string;
  item_name: string;
  spec: string;
  unit: string;
  unit_price: number;
  quantity: number;
  discount_rate: number;
  amount: number;
  remark: string;
}

export interface PaymentRecord {
  id: number;
  payment_no: string;
  payment_type: string;
  payment_type_label: string;
  payment_date: string;
  customer?: number | null;
  supplier?: number | null;
  partner_code: string;
  partner_name: string;
  amount: string;
  account: string;
  payment_method: string;
  remark: string;
}

export interface InvoiceRecord {
  id: number;
  record_no: string;
  invoice_no: string;
  invoice_date: string;
  customer?: number | null;
  business_document?: number | null;
  business_document_no?: string;
  partner_code: string;
  partner_name: string;
  invoice_type: string;
  invoice_type_label: string;
  amount: string;
  status: string;
  status_label: string;
  remark: string;
}

export interface ProductionWageRecord {
  id: number;
  record_no: string;
  work_date: string;
  employee: number;
  employee_code: string;
  employee_name: string;
  work_content: string;
  piece_count: number;
  unit_wage: string;
  amount: string;
  remark: string;
  created_at?: string;
  updated_at?: string;
}

export interface PartnerOption {
  id: number;
  code: string;
  name: string;
  contact_name: string;
  phone: string;
  address: string;
  opening_balance?: string;
  created_at?: string;
}

export interface ItemOption {
  id: number;
  code: string;
  name: string;
  spec: string;
  unit: string;
  item_type: string;
  sale_price: string;
  purchase_price: string;
}

export interface WarehouseOption {
  id: number;
  code: string;
  name: string;
  phone: string;
  address: string;
}

export interface EmployeeOption {
  id: number;
  code: string;
  name: string;
  phone: string;
  position: string;
  department: string;
  remark: string;
  created_at?: string;
}

export interface AppConfig {
  app_name: string;
  app_title: string;
  company_name: string;
  version: string;
}

export interface SetupStatus {
  initialized: boolean;
}

export interface BackupRecord {
  id: number;
  backup_type: string;
  backup_type_label: string;
  status: string;
  status_label: string;
  file_path: string;
  file_size: number;
  operator: string;
  error_message: string;
  created_at: string;
}

export interface SystemStatus {
  database: string;
  service: string;
  latest_backup: BackupRecord | null;
  latest_success_backup: BackupRecord | null;
}

export interface ImportBatch {
  id: number;
  source_type: string;
  source_file: string;
  import_mode: string;
  status: string;
  total_rows: number;
  created_rows: number;
  updated_rows: number;
  skipped_rows: number;
  error_rows: number;
  snapshot_path: string;
  summary: Record<string, unknown>;
  error_message: string;
  started_at: string;
  completed_at: string | null;
}

export interface CurrentUser {
  id: number;
  username: string;
  is_staff: boolean;
}

export interface UserAccount {
  id: number;
  username: string;
  is_staff: boolean;
  is_active: boolean;
  date_joined: string;
  last_login: string | null;
}
