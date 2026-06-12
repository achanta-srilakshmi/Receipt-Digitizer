export interface LineItem {
	description: string;
	quantity: number | null;
	unitPrice: number | null;
	amount: number;
}

export interface ExtractedReceipt {
	vendor: string;
	date: string;
	currency: string;
	lineItems: LineItem[];
	subtotal: number;
	tax: number;
	total: number;
}

export interface ValidationResult {
	status: "PASS" | "WARN" | "FAIL";
	flags: string[];
	confidence: Record<string, number>;
}

export interface ReceiptResponse {
	receiptId: string;
	status: string;
	extracted: ExtractedReceipt;
	validation: ValidationResult;
}

export interface ReceiptHistoryItem {
	receiptId: string;
	vendor: string | null;
	receiptDate: string | null;
	total: number | null;
	validationStatus: string | null;
	createdAt: string;
}
