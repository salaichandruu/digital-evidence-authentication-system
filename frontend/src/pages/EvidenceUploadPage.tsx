import React, { useEffect, useState } from "react";
import { CheckCircle2, FileUp, ShieldCheck, X } from "lucide-react";
import api from "../api/client";
import { EvidenceFile, Investigation } from "../types";

const ALLOWED_EXT = ["jpg", "jpeg", "png", "webp", "mp4", "avi", "mov", "mp3", "wav", "pdf", "doc", "docx", "csv", "txt"];

export const EvidenceUploadPage: React.FC = () => {
  const [cases, setCases] = useState<Investigation[]>([]);
  const [selectedCase, setSelectedCase] = useState<string>("");
  const [description, setDescription] = useState("");
  const [files, setFiles] = useState<File[]>([]);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [uploaded, setUploaded] = useState<EvidenceFile[]>([]);

  useEffect(() => {
    api.get("/investigations/").then((res) => {
      const list = res.data.results ?? res.data;
      setCases(list);
      if (list.length > 0) setSelectedCase(String(list[0].id));
    });
  }, []);

  const addFiles = (incoming: FileList | null) => {
    if (!incoming) return;
    setError("");
    const valid: File[] = [];
    for (const f of Array.from(incoming)) {
      const ext = f.name.split(".").pop()?.toLowerCase() || "";
      if (!ALLOWED_EXT.includes(ext)) {
        setError(`Unsupported file '${f.name}'. Allowed: ${ALLOWED_EXT.join(", ")}`);
        continue;
      }
      if (f.size > 100 * 1024 * 1024) {
        setError(`File '${f.name}' exceeds 100 MB limit.`);
        continue;
      }
      valid.push(f);
    }
    setFiles((prev) => [...prev, ...valid]);
  };

  const handleUpload = async () => {
    if (!selectedCase || files.length === 0) return;
    setUploading(true);
    setError("");
    const formData = new FormData();
    formData.append("investigation", selectedCase);
    formData.append("description", description);
    files.forEach((f) => formData.append("files", f));

    try {
      const res = await api.post("/evidence/upload/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setUploaded(res.data.evidence || []);
      setFiles([]);
      setDescription("");
    } catch (err: any) {
      setError(err.response?.data?.detail || "Upload failed.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white">Digital Evidence Upload</h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Files are hashed with SHA-256 and encrypted at rest using AES-256-GCM immediately upon ingestion
        </p>
      </div>

      {error && <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/30 text-xs text-rose-300">{error}</div>}

      <div className="bg-[#0D1322] border border-slate-800 rounded-xl p-6 space-y-4 text-xs">
        <div>
          <label className="block text-slate-300 mb-1.5 font-medium">Link to Investigation Case *</label>
          <select
            value={selectedCase}
            onChange={(e) => setSelectedCase(e.target.value)}
            className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white"
          >
            {cases.length === 0 && <option value="">No investigation cases available — create one first</option>}
            {cases.map((c) => (
              <option key={c.id} value={c.id}>
                {c.case_id} — {c.title}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-slate-300 mb-1.5 font-medium">Evidence Notes / Acquisition Context</label>
          <input
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="e.g., Extracted from suspect mobile device / email attachment"
            className="w-full bg-[#070B14] border border-slate-700 rounded-lg px-3 py-2.5 text-white"
          />
        </div>

        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragging(false);
            addFiles(e.dataTransfer.files);
          }}
          className={`border-2 border-dashed rounded-xl p-8 text-center transition-colors ${
            dragging ? "border-blue-500 bg-blue-500/10" : "border-slate-700 bg-[#070B14]"
          }`}
        >
          <FileUp className="h-10 w-10 text-blue-400 mx-auto mb-3" />
          <p className="text-sm font-medium text-white">Drag &amp; drop evidence files here</p>
          <p className="text-slate-400 mt-1">
            Supported: JPG, PNG, WEBP, MP4, AVI, MOV, MP3, WAV, PDF, DOC, DOCX, CSV, TXT (Max 100 MB)
          </p>
          <label className="mt-4 inline-block px-4 py-2 bg-slate-800 hover:bg-slate-700 text-white rounded-lg cursor-pointer">
            Browse Files
            <input type="file" multiple className="hidden" onChange={(e) => addFiles(e.target.files)} />
          </label>
        </div>

        {files.length > 0 && (
          <div className="space-y-2">
            <div className="font-semibold text-slate-300">Queued Files ({files.length})</div>
            {files.map((f, idx) => (
              <div key={idx} className="flex items-center justify-between bg-[#070B14] border border-slate-800 px-3 py-2 rounded-lg">
                <span className="text-slate-200 truncate">{f.name} ({(f.size / 1024).toFixed(1)} KB)</span>
                <button onClick={() => setFiles((prev) => prev.filter((_, i) => i !== idx))} className="text-slate-400 hover:text-rose-400">
                  <X className="h-4 w-4" />
                </button>
              </div>
            ))}
          </div>
        )}

        <button
          onClick={handleUpload}
          disabled={uploading || files.length === 0 || !selectedCase}
          className="w-full py-2.5 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white font-semibold rounded-lg flex items-center justify-center gap-2"
        >
          <ShieldCheck className="h-4 w-4" />
          {uploading ? "Hashing & Encrypting..." : "Ingest, Hash (SHA-256) & Encrypt (AES-256-GCM)"}
        </button>
      </div>

      {uploaded.length > 0 && (
        <div className="bg-emerald-500/10 border border-emerald-500/30 rounded-xl p-5 space-y-3">
          <div className="flex items-center gap-2 text-emerald-300 font-semibold text-sm">
            <CheckCircle2 className="h-5 w-5" /> Evidence Secured &amp; Encrypted
          </div>
          {uploaded.map((ev) => (
            <div key={ev.id} className="bg-[#070B14] border border-slate-800 rounded-lg p-3 text-xs space-y-1">
              <div className="flex justify-between">
                <span className="font-mono text-cyan-400 font-semibold">{ev.evidence_id}</span>
                <span className="text-slate-400">{ev.original_filename}</span>
              </div>
              <div className="font-mono text-[11px] text-emerald-300 break-all">
                SHA-256: {ev.hash_record?.original_hash}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
