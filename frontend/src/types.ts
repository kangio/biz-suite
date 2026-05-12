export interface BusinessDocument {
  id: number;
  document_no: string;
  document_type: string;
  document_type_label: string;
  document_date: string;
  partner_name: string;
  total_amount: string;
  status: string;
  status_label: string;
  remark: string;
}
