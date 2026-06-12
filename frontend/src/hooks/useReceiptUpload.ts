import { useCallback, useState } from "react";

import { uploadReceipt } from "../lib/api";
import type { ReceiptResponse } from "../types/receipt";

type UploadStatus = "idle" | "enhancing" | "extracting" | "validating" | "complete" | "failed";
type UseReceiptUploadParams = {
  onSuccess?: (receipt: ReceiptResponse) => void | Promise<void>;
};
type UseReceiptUploadReturn = {
  file: File | null;
  status: UploadStatus;
  receipt: ReceiptResponse | null;
  error: string | null;
  handleFileSelected: (file: File) => Promise<void>;
  reset: () => void;
};

export function useReceiptUpload(params: UseReceiptUploadParams = {}): UseReceiptUploadReturn {
  const { onSuccess } = params;
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<UploadStatus>("idle");
  const [receipt, setReceipt] = useState<ReceiptResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFileSelected = useCallback(async (selectedFile: File) => {
    setFile(selectedFile);
    setStatus("enhancing");
    setError(null);

    try {
      // Start pipeline simulation timers
      const extractTimer = window.setTimeout(() => {
        setStatus("extracting");
      }, 1500);

      const validatingTimer = window.setTimeout(() => {
        setStatus("validating");
      }, 3000);

      // Parallel API call (will complete at its own pace)
      const response = await uploadReceipt(selectedFile);

      // Cleanup timers in case they haven't fired yet
      clearTimeout(extractTimer);
      clearTimeout(validatingTimer);

      // Update state on success
      setStatus("complete");
      setReceipt(response);
      await onSuccess?.(response);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "Upload failed.";
      setStatus("failed");
      setError(errorMessage);
    }
  }, []);

  const reset = useCallback(() => {
    setFile(null);
    setStatus("idle");
    setReceipt(null);
    setError(null);
  }, []);

  return {
    file,
    status,
    receipt,
    error,
    handleFileSelected,
    reset,
  };
}
