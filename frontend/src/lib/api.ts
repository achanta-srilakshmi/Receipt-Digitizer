import type {
	ExtractedReceipt,
	LineItem,
	ReceiptHistoryItem,
	ReceiptResponse,
	ValidationResult,
} from "../types/receipt";

type ApiLineItem = {
	description: string;
	quantity: number | null;
	unit_price: number | null;
	amount: number;
};

type ApiExtractedReceipt = {
	vendor: string;
	date: string;
	currency: string;
	line_items: ApiLineItem[];
	subtotal: number;
	tax: number;
	total: number;
};

type ApiValidationResult = {
	status: "PASS" | "WARN" | "FAIL";
	flags: string[];
	confidence: Record<string, number>;
};

type ApiReceiptResponse = {
	receipt_id: string;
	status: string;
	extracted: ApiExtractedReceipt;
	validation: ApiValidationResult;
};

type ApiReceiptHistoryItem = {
	receipt_id: string;
	vendor: string | null;
	receipt_date: string | null;
	total: number | null;
	validation_status: string | null;
	created_at: string;
};

const API_BASE_URL = (
    import.meta as ImportMeta & { env: { VITE_API_URL?: string } }
).env.VITE_API_URL;

const REQUEST_TIMEOUT_MS = 45000;

function buildUrl(path: string): string {
    if (!API_BASE_URL) {
        throw new Error("VITE_API_URL is not set. Create frontend/.env and restart Vite.");
    }
    return `${API_BASE_URL.replace(/\/$/, "")}${path}`;
}

async function fetchWithTimeout(
    input: RequestInfo | URL,
    init: RequestInit = {},
    timeoutMs = REQUEST_TIMEOUT_MS,
): Promise<Response> {
    const controller = new AbortController();
    const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs);

    try {
        return await fetch(input, {
            ...init,
            signal: controller.signal,
        });
    } catch (err) {
        if (err instanceof DOMException && err.name === "AbortError") {
            throw new Error("Request timed out. Check whether the backend is running and reachable.");
        }
        throw err;
    } finally {
        clearTimeout(timeoutId);
    }
}

async function parseError(response: Response): Promise<Error> {
	try {
		const payload = (await response.json()) as { detail?: { message?: string } | string };
		if (typeof payload.detail === "string") {
			return new Error(payload.detail);
		}
		if (payload.detail && typeof payload.detail.message === "string") {
			return new Error(payload.detail.message);
		}
	} catch {
		// Fall back to generic message below.
	}
	return new Error(`Request failed with status ${response.status}`);
}

function mapLineItem(item: ApiLineItem): LineItem {
	return {
		description: item.description,
		quantity: item.quantity,
		unitPrice: item.unit_price,
		amount: item.amount,
	};
}

function mapExtractedReceipt(extracted: ApiExtractedReceipt): ExtractedReceipt {
	return {
		vendor: extracted.vendor,
		date: extracted.date,
		currency: extracted.currency,
		lineItems: extracted.line_items.map(mapLineItem),
		subtotal: extracted.subtotal,
		tax: extracted.tax,
		total: extracted.total,
	};
}

function mapValidationResult(validation: ApiValidationResult): ValidationResult {
	return {
		status: validation.status,
		flags: validation.flags,
		confidence: validation.confidence,
	};
}

function mapReceiptResponse(data: ApiReceiptResponse): ReceiptResponse {
	return {
		receiptId: data.receipt_id,
		status: data.status,
		extracted: mapExtractedReceipt(data.extracted),
		validation: mapValidationResult(data.validation),
	};
}

function mapHistoryItem(item: ApiReceiptHistoryItem): ReceiptHistoryItem {
	return {
		receiptId: item.receipt_id,
		vendor: item.vendor,
		receiptDate: item.receipt_date,
		total: item.total,
		validationStatus: item.validation_status,
		createdAt: item.created_at,
	};
}

export async function uploadReceipt(file: File): Promise<ReceiptResponse> {
	const formData = new FormData();
	formData.append("file", file);

	const response = await fetchWithTimeout(buildUrl("/api/receipts/upload"), {
		method: "POST",
		body: formData,
	});

	if (!response.ok) {
		throw await parseError(response);
	}

	const payload = (await response.json()) as ApiReceiptResponse;
	return mapReceiptResponse(payload);
}

export async function getReceipt(receiptId: string): Promise<ReceiptResponse> {
	const response = await fetchWithTimeout(buildUrl(`/api/receipts/${receiptId}`), {
		method: "GET",
	});

	if (!response.ok) {
		throw await parseError(response);
	}

	const payload = (await response.json()) as ApiReceiptResponse;
	return mapReceiptResponse(payload);
}

export async function getReceiptHistory(): Promise<ReceiptHistoryItem[]> {
	const response = await fetchWithTimeout(buildUrl("/api/receipts/"), {
		method: "GET",
	});

	if (!response.ok) {
		throw await parseError(response);
	}

	const payload = (await response.json()) as ApiReceiptHistoryItem[];
	return payload.map(mapHistoryItem);
}

export async function exportReceiptPdf(receiptId: string): Promise<void> {
	const response = await fetchWithTimeout(buildUrl(`/api/receipts/${receiptId}/export`), {
		method: "GET",
	});

	if (!response.ok) {
		throw await parseError(response);
	}

	const pdfBlob = await response.blob();
	const url = URL.createObjectURL(pdfBlob);
	const anchor = document.createElement("a");
	anchor.href = url;
	anchor.download = `receipt_${receiptId}.pdf`;
	document.body.appendChild(anchor);
	anchor.click();
	document.body.removeChild(anchor);
	URL.revokeObjectURL(url);
}
