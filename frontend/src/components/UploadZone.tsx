import { useMemo, useRef, useState } from "react";

type UploadZoneProps = {
  onFileSelected: (file: File) => void;
};

const MAX_SIZE_BYTES = 20 * 1024 * 1024;

export function UploadZone({ onFileSelected }: UploadZoneProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [preview, setPreview] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const [fileSize, setFileSize] = useState<number | null>(null);

  const zoneClasses = useMemo(
    () =>
      [
        "border-2 border-dashed rounded-xl p-6 text-center transition-colors cursor-pointer",
        isDragging
          ? "border-blue-500 bg-blue-50"
          : "border-slate-300 bg-white hover:border-blue-400",
      ].join(" "),
    [isDragging]
  );

  const openFilePicker = () => {
    inputRef.current?.click();
  };

  const validateAndHandleFile = (file: File) => {
    if (!["image/jpeg", "image/png"].includes(file.type)) {
      setError("Only JPEG and PNG files are supported.");
      return;
    }

    if (file.size > MAX_SIZE_BYTES) {
      setError("File exceeds 20MB limit.");
      return;
    }

    setError(null);
    setFileName(file.name);
    setFileSize(file.size);
    const objectUrl = URL.createObjectURL(file);
    setPreview(objectUrl);
    onFileSelected(file);
  };

  const onInputChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) {
      return;
    }
    validateAndHandleFile(file);
  };

  const onDragOver = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(true);
  };

  const onDragLeave = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);
  };

  const onDrop = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);
    const file = event.dataTransfer.files?.[0];
    if (!file) {
      return;
    }
    validateAndHandleFile(file);
  };

  return (
    <div>
      <div
        className={zoneClasses}
        onClick={openFilePicker}
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
        onDrop={onDrop}
      >
        <input
          ref={inputRef}
          type="file"
          accept="image/jpeg,image/png"
          className="hidden"
          onChange={onInputChange}
        />
        <p className="text-slate-700 font-medium">Drag and drop a receipt image here</p>
        <p className="text-slate-500 text-sm mt-1">or click to browse (JPEG/PNG, max 20MB)</p>
      </div>

      {error ? <p className="mt-3 text-sm text-red-600">{error}</p> : null}

      {preview && fileName && fileSize !== null ? (
        <div className="mt-4 rounded-xl border border-slate-200 p-4 bg-slate-50">
          <img src={preview} alt="Receipt preview" className="h-40 w-auto rounded-md border border-slate-200" />
          <p className="mt-3 text-sm font-medium text-slate-700">{fileName}</p>
          <p className="text-xs text-slate-500">{(fileSize / (1024 * 1024)).toFixed(2)} MB</p>
        </div>
      ) : null}
    </div>
  );
}
